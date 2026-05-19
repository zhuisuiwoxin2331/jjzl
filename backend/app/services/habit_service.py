"""
习惯服务模块

该模块提供习惯管理和打卡相关的业务逻辑，包括：
- 习惯CRUD操作
- 预设习惯创建
- 打卡/取消打卡
- 连续天数计算
- 打卡日历生成
- 完成率统计

所有方法均为静态方法，通过数据库会话进行操作
"""

import logging
from sqlalchemy.orm import Session
from sqlalchemy import and_, func, distinct
from typing import List, Optional
from datetime import datetime, timedelta, date
from app.models.models import Habit, Checkin, HabitFrequency
from app.schemas.schemas import HabitCreate, HabitUpdate

# 配置日志
logger = logging.getLogger(__name__)


class HabitService:
    """
    习惯服务类
    
    提供习惯管理和打卡相关的所有业务逻辑方法
    """
    
    @staticmethod
    def get_habits_by_user(db: Session, user_id: int, include_inactive: bool = False) -> List[Habit]:
        """
        获取用户的习惯列表
        
        Args:
            db: 数据库会话
            user_id: 用户ID
            include_inactive: 是否包含已禁用的习惯
        
        Returns:
            List[Habit]: 习惯列表（按创建时间倒序）
        """
        logger.debug(f"获取用户习惯列表: user_id={user_id}, include_inactive={include_inactive}")
        
        query = db.query(Habit).filter(Habit.user_id == user_id)
        if not include_inactive:
            query = query.filter(Habit.is_active == True)
        
        return query.order_by(Habit.created_at.desc()).all()

    @staticmethod
    def get_habit_by_id(db: Session, habit_id: int, user_id: int) -> Optional[Habit]:
        """
        根据ID获取习惯（验证用户权限）
        
        Args:
            db: 数据库会话
            habit_id: 习惯ID
            user_id: 用户ID
        
        Returns:
            Optional[Habit]: 习惯对象，如果不存在或无权限返回None
        """
        logger.debug(f"获取习惯详情: habit_id={habit_id}, user_id={user_id}")
        
        return db.query(Habit).filter(
            and_(Habit.id == habit_id, Habit.user_id == user_id)
        ).first()

    @staticmethod
    def create_habit(db: Session, user_id: int, habit_data: HabitCreate) -> Habit:
        """
        创建新习惯
        
        Args:
            db: 数据库会话
            user_id: 用户ID
            habit_data: 习惯创建数据
        
        Returns:
            Habit: 创建的习惯对象
        """
        logger.info(f"创建习惯: user_id={user_id}, name={habit_data.name}")
        
        db_habit = Habit(
            user_id=user_id,
            name=habit_data.name,
            icon=habit_data.icon,
            color=habit_data.color,
            frequency=habit_data.frequency,
            target_times=habit_data.target_times,
            is_preset=False
        )
        
        db.add(db_habit)
        db.commit()
        db.refresh(db_habit)
        
        logger.info(f"习惯创建成功: habit_id={db_habit.id}")
        return db_habit

    @staticmethod
    def create_preset_habits(db: Session, user_id: int) -> List[Habit]:
        """
        为新用户创建预设习惯
        
        预设习惯包括：早起、喝水、运动、阅读、早睡
        
        Args:
            db: 数据库会话
            user_id: 用户ID
        
        Returns:
            List[Habit]: 创建的预设习惯列表
        """
        logger.info(f"为用户创建预设习惯: user_id={user_id}")
        
        presets = [
            {"name": "早起", "icon": "🌅", "color": "#FF9800"},
            {"name": "喝水", "icon": "💧", "color": "#2196F3"},
            {"name": "运动", "icon": "🏃", "color": "#4CAF50"},
            {"name": "阅读", "icon": "📚", "color": "#9C27B0"},
            {"name": "早睡", "icon": "🌙", "color": "#673AB7"},
        ]
        
        habits = []
        for preset in presets:
            db_habit = Habit(
                user_id=user_id,
                is_preset=True,
                frequency=HabitFrequency.DAILY,
                target_times=1,
                **preset
            )
            db.add(db_habit)
            habits.append(db_habit)
        
        db.commit()
        for h in habits:
            db.refresh(h)
        
        logger.info(f"预设习惯创建完成: user_id={user_id}, count={len(habits)}")
        return habits

    @staticmethod
    def update_habit(db: Session, habit_id: int, user_id: int, habit_data: HabitUpdate) -> Optional[Habit]:
        """
        更新习惯信息
        
        Args:
            db: 数据库会话
            habit_id: 习惯ID
            user_id: 用户ID
            habit_data: 习惯更新数据
        
        Returns:
            Optional[Habit]: 更新后的习惯对象，如果不存在返回None
        """
        logger.info(f"更新习惯: habit_id={habit_id}, user_id={user_id}")
        
        db_habit = HabitService.get_habit_by_id(db, habit_id, user_id)
        if not db_habit:
            logger.warning(f"习惯不存在: habit_id={habit_id}")
            return None
        
        update_data = habit_data.model_dump(exclude_unset=True)
        for key, value in update_data.items():
            setattr(db_habit, key, value)
        
        db.commit()
        db.refresh(db_habit)
        
        logger.info(f"习惯更新成功: habit_id={habit_id}")
        return db_habit

    @staticmethod
    def delete_habit(db: Session, habit_id: int, user_id: int) -> bool:
        """
        删除习惯
        
        Args:
            db: 数据库会话
            habit_id: 习惯ID
            user_id: 用户ID
        
        Returns:
            bool: 删除是否成功
        """
        logger.info(f"删除习惯: habit_id={habit_id}, user_id={user_id}")
        
        db_habit = HabitService.get_habit_by_id(db, habit_id, user_id)
        if not db_habit:
            logger.warning(f"删除失败，习惯不存在: habit_id={habit_id}")
            return False
        
        db.delete(db_habit)
        db.commit()
        
        logger.info(f"习惯删除成功: habit_id={habit_id}")
        return True

    @staticmethod
    def get_checkins_by_date(db: Session, user_id: int, checkin_date: str) -> List[Checkin]:
        """
        获取指定日期的打卡记录
        
        Args:
            db: 数据库会话
            user_id: 用户ID
            checkin_date: 日期（格式：YYYY-MM-DD）
        
        Returns:
            List[Checkin]: 打卡记录列表
        """
        logger.debug(f"获取日期打卡记录: user_id={user_id}, date={checkin_date}")
        
        return db.query(Checkin).filter(
            and_(Checkin.user_id == user_id, Checkin.checkin_date == checkin_date)
        ).all()

    @staticmethod
    def checkin(db: Session, user_id: int, habit_id: int, checkin_date: str) -> tuple:
        """打卡操作，返回(打卡记录, 是否已打卡)"""
        logger.info(f"打卡操作: user_id={user_id}, habit_id={habit_id}, date={checkin_date}")

        existing = db.query(Checkin).filter(
            and_(
                Checkin.habit_id == habit_id,
                Checkin.user_id == user_id,
                Checkin.checkin_date == checkin_date
            )
        ).first()

        if existing:
            logger.debug(f"当天已打卡")
            return existing, True

        db_checkin = Checkin(
            habit_id=habit_id,
            user_id=user_id,
            checkin_date=checkin_date
        )

        db.add(db_checkin)
        db.commit()
        db.refresh(db_checkin)

        logger.info(f"打卡成功: checkin_id={db_checkin.id}")
        return db_checkin, False

    @staticmethod
    def undo_checkin(db: Session, user_id: int, habit_id: int, checkin_date: str) -> bool:
        """
        取消打卡操作
        
        Args:
            db: 数据库会话
            user_id: 用户ID
            habit_id: 习惯ID
            checkin_date: 打卡日期
        
        Returns:
            bool: 取消是否成功
        """
        logger.info(f"取消打卡: user_id={user_id}, habit_id={habit_id}, date={checkin_date}")
        
        db_checkin = db.query(Checkin).filter(
            and_(
                Checkin.habit_id == habit_id,
                Checkin.user_id == user_id,
                Checkin.checkin_date == checkin_date
            )
        ).first()
        
        if not db_checkin:
            logger.warning(f"取消失败，打卡记录不存在")
            return False
        
        db.delete(db_checkin)
        db.commit()
        
        logger.info(f"取消打卡成功")
        return True

    @staticmethod
    def calculate_streak(db: Session, user_id: int, habit_id: int) -> int:
        """计算当前连续打卡天数"""
        logger.debug(f"计算连续天数: user_id={user_id}, habit_id={habit_id}")

        habit = db.query(Habit).filter(Habit.id == habit_id).first()
        if not habit:
            return 0

        checkins = db.query(Checkin).filter(
            and_(Checkin.user_id == user_id, Checkin.habit_id == habit_id)
        ).order_by(Checkin.checkin_date.desc()).all()

        if not checkins:
            return 0

        today = date.today()
        today_str = today.isoformat()
        yesterday_str = (today - timedelta(days=1)).isoformat()

        if habit.frequency == HabitFrequency.DAILY:
            if checkins[0].checkin_date not in [today_str, yesterday_str]:
                return 0

            streak = 0
            current_date = date.fromisoformat(checkins[0].checkin_date)

            for checkin in checkins:
                checkin_date_obj = date.fromisoformat(checkin.checkin_date)
                expected_date = current_date - timedelta(days=streak)

                if checkin_date_obj == expected_date:
                    streak += 1
                else:
                    break
        elif habit.frequency == HabitFrequency.WEEKLY:
            streak = 0
            current_week = today.isocalendar()[1]
            current_year = today.year

            for checkin in checkins:
                checkin_date_obj = date.fromisoformat(checkin.checkin_date)
                checkin_week = checkin_date_obj.isocalendar()[1]
                checkin_year = checkin_date_obj.year

                if checkin_year == current_year and checkin_week == current_week:
                    streak += 1
                    current_week -= 1
                    if current_week < 1:
                        current_year -= 1
                        current_week = 52
                elif checkin_year == current_year - 1 and current_week == 52 and checkin_week == 1:
                    break
                else:
                    break
        elif habit.frequency == HabitFrequency.WEEKDAY:
            streak = 0
            current_date = date.fromisoformat(checkins[0].checkin_date)

            for checkin in checkins:
                checkin_date_obj = date.fromisoformat(checkin.checkin_date)
                expected_date = current_date - timedelta(days=streak * 7)

                if checkin_date_obj.weekday() < 5 and checkin_date_obj == expected_date:
                    streak += 1
                else:
                    break
        else:
            streak = 0
            current_date = date.fromisoformat(checkins[0].checkin_date)

            for checkin in checkins:
                checkin_date_obj = date.fromisoformat(checkin.checkin_date)
                expected_date = current_date - timedelta(days=streak)

                if checkin_date_obj == expected_date:
                    streak += 1
                else:
                    break

        logger.debug(f"连续天数计算结果: {streak}")
        return streak

    @staticmethod
    def get_longest_streak(db: Session, user_id: int, habit_id: int) -> int:
        """
        获取历史最长连续打卡天数
        
        Args:
            db: 数据库会话
            user_id: 用户ID
            habit_id: 习惯ID
        
        Returns:
            int: 最长连续天数
        """
        logger.debug(f"获取最长连续天数: user_id={user_id}, habit_id={habit_id}")
        
        checkins = db.query(Checkin).filter(
            and_(Checkin.user_id == user_id, Checkin.habit_id == habit_id)
        ).order_by(Checkin.checkin_date.asc()).all()
        
        if not checkins:
            return 0
        
        longest = 1
        current = 1
        
        for i in range(1, len(checkins)):
            prev_date = date.fromisoformat(checkins[i-1].checkin_date)
            curr_date = date.fromisoformat(checkins[i].checkin_date)
            
            if (curr_date - prev_date).days == 1:
                current += 1
                longest = max(longest, current)
            else:
                current = 1
        
        logger.debug(f"最长连续天数: {longest}")
        return longest

    @staticmethod
    def get_checkin_calendar(db: Session, user_id: int, habit_id: int, year: int, month: int) -> dict:
        """
        获取习惯的月度打卡日历
        
        返回指定月份中已打卡的日期
        
        Args:
            db: 数据库会话
            user_id: 用户ID
            habit_id: 习惯ID
            year: 年份
            month: 月份
        
        Returns:
            dict: 日历数据，key为日期（1-31），value为True表示已打卡
        """
        logger.debug(f"获取打卡日历: user_id={user_id}, habit_id={habit_id}, {year}-{month}")
        
        from calendar import monthrange
        _, last_day = monthrange(year, month)
        
        start_date = f"{year}-{month:02d}-01"
        end_date = f"{year}-{month:02d}-{last_day:02d}"
        
        checkins = db.query(Checkin).filter(
            and_(
                Checkin.user_id == user_id,
                Checkin.habit_id == habit_id,
                Checkin.checkin_date >= start_date,
                Checkin.checkin_date <= end_date
            )
        ).all()
        
        calendar = {}
        for checkin in checkins:
            day = int(checkin.checkin_date.split("-")[2])
            calendar[day] = True
        
        logger.debug(f"日历数据: {len(calendar)} 天已打卡")
        return calendar

    @staticmethod
    def get_completion_rate(db: Session, user_id: int, habit_id: int, days: int = 30) -> float:
        """
        计算习惯完成率
        
        完成率 = 打卡天数 / 统计天数 * 100%
        
        Args:
            db: 数据库会话
            user_id: 用户ID
            habit_id: 习惯ID
            days: 统计天数（默认30天）
        
        Returns:
            float: 完成率（保留1位小数）
        """
        logger.debug(f"计算完成率: user_id={user_id}, habit_id={habit_id}, days={days}")
        
        today = date.today()
        start_date = (today - timedelta(days=days-1)).isoformat()
        
        checkins = db.query(func.count(func.distinct(Checkin.checkin_date))).filter(
            and_(
                Checkin.user_id == user_id,
                Checkin.habit_id == habit_id,
                Checkin.checkin_date >= start_date
            )
        ).scalar()
        
        rate = round(checkins / days * 100, 1)
        logger.debug(f"完成率: {rate}%")
        
        return rate
