"""
日记服务模块

该模块提供日记管理相关的业务逻辑，包括：
- 日记CRUD操作
- 按日期查询日记
- 按月份查询日记列表
- 心情趋势统计

所有方法均为静态方法，通过数据库会话进行操作
"""

import logging
from sqlalchemy.orm import Session
from sqlalchemy import and_, func
from typing import List, Optional
from datetime import datetime, date, timedelta
from app.models.models import Diary
from app.schemas.schemas import DiaryCreate

# 配置日志
logger = logging.getLogger(__name__)


class DiaryService:
    """
    日记服务类
    
    提供日记管理相关的所有业务逻辑方法
    """
    
    @staticmethod
    def get_diaries_by_user(db: Session, user_id: int, limit: int = 30) -> List[Diary]:
        """
        获取用户的日记列表
        
        Args:
            db: 数据库会话
            user_id: 用户ID
            limit: 返回数量限制（默认30条）
        
        Returns:
            List[Diary]: 日记列表（按日期倒序）
        """
        logger.debug(f"获取日记列表: user_id={user_id}, limit={limit}")
        
        return db.query(Diary).filter(
            Diary.user_id == user_id
        ).order_by(Diary.diary_date.desc()).limit(limit).all()

    @staticmethod
    def get_diary_by_id(db: Session, diary_id: int, user_id: int) -> Optional[Diary]:
        """
        根据ID获取日记（验证用户权限）
        
        Args:
            db: 数据库会话
            diary_id: 日记ID
            user_id: 用户ID
        
        Returns:
            Optional[Diary]: 日记对象，如果不存在或无权限返回None
        """
        logger.debug(f"获取日记详情: diary_id={diary_id}, user_id={user_id}")
        
        return db.query(Diary).filter(
            and_(Diary.id == diary_id, Diary.user_id == user_id)
        ).first()

    @staticmethod
    def get_diary_by_date(db: Session, user_id: int, diary_date: str) -> Optional[Diary]:
        """
        根据日期获取日记
        
        Args:
            db: 数据库会话
            user_id: 用户ID
            diary_date: 日期（格式：YYYY-MM-DD）
        
        Returns:
            Optional[Diary]: 日记对象，如果不存在返回None
        """
        logger.debug(f"按日期获取日记: user_id={user_id}, date={diary_date}")
        
        return db.query(Diary).filter(
            and_(Diary.user_id == user_id, Diary.diary_date == diary_date)
        ).first()

    @staticmethod
    def create_diary(db: Session, user_id: int, diary_data: DiaryCreate) -> Diary:
        """
        创建/更新日记
        
        如果当天已有日记，则更新内容（避免重复记录）
        
        Args:
            db: 数据库会话
            user_id: 用户ID
            diary_data: 日记创建数据
        
        Returns:
            Diary: 创建或更新后的日记对象
        """
        logger.info(f"创建/更新日记: user_id={user_id}, date={diary_data.diary_date}")
        
        # 检查当天是否已有日记
        existing = DiaryService.get_diary_by_date(db, user_id, diary_data.diary_date)
        
        if existing:
            # 更新现有日记
            logger.debug(f"当天已有日记，执行更新操作")
            existing.mood = diary_data.mood
            existing.content = diary_data.content
            db.commit()
            db.refresh(existing)
            return existing
        
        # 创建新日记
        db_diary = Diary(
            user_id=user_id,
            mood=diary_data.mood,
            content=diary_data.content,
            diary_date=diary_data.diary_date
        )
        
        db.add(db_diary)
        db.commit()
        db.refresh(db_diary)
        
        logger.info(f"日记创建成功: diary_id={db_diary.id}")
        return db_diary

    @staticmethod
    def delete_diary(db: Session, diary_id: int, user_id: int) -> bool:
        """
        删除日记
        
        Args:
            db: 数据库会话
            diary_id: 日记ID
            user_id: 用户ID
        
        Returns:
            bool: 删除是否成功
        """
        logger.info(f"删除日记: diary_id={diary_id}, user_id={user_id}")
        
        db_diary = DiaryService.get_diary_by_id(db, diary_id, user_id)
        if not db_diary:
            logger.warning(f"删除失败，日记不存在: diary_id={diary_id}")
            return False
        
        db.delete(db_diary)
        db.commit()
        
        logger.info(f"日记删除成功: diary_id={diary_id}")
        return True

    @staticmethod
    def get_diaries_by_month(db: Session, user_id: int, year: int, month: int) -> List[Diary]:
        """
        获取指定月份的日记列表
        
        Args:
            db: 数据库会话
            user_id: 用户ID
            year: 年份
            month: 月份
        
        Returns:
            List[Diary]: 日记列表（按日期升序）
        """
        logger.debug(f"按月份获取日记: user_id={user_id}, {year}-{month}")
        
        start_date = f"{year}-{month:02d}-01"
        end_date = f"{year}-{month:02d}-31"
        
        return db.query(Diary).filter(
            and_(
                Diary.user_id == user_id,
                Diary.diary_date >= start_date,
                Diary.diary_date <= end_date
            )
        ).order_by(Diary.diary_date.asc()).all()

    @staticmethod
    def count_diaries(db: Session, user_id: int) -> int:
        """
        获取用户日记总数
        
        Args:
            db: 数据库会话
            user_id: 用户ID
        
        Returns:
            int: 日记总数
        """
        logger.debug(f"统计日记总数: user_id={user_id}")
        return db.query(func.count(Diary.id)).filter(Diary.user_id == user_id).scalar()

    @staticmethod
    def get_mood_trend(db: Session, user_id: int, days: int = 30) -> List[dict]:
        """
        获取心情趋势数据
        
        返回最近N天的心情记录，用于图表展示
        
        Args:
            db: 数据库会话
            user_id: 用户ID
            days: 统计天数（默认30天）
        
        Returns:
            List[dict]: 心情趋势数据，格式为[{"date": "YYYY-MM-DD", "mood": "心情值"}]
        """
        logger.debug(f"获取心情趋势: user_id={user_id}, days={days}")
        
        today = date.today()
        start_date = (today - timedelta(days=days-1)).isoformat()
        
        diaries = db.query(Diary).filter(
            and_(
                Diary.user_id == user_id,
                Diary.diary_date >= start_date
            )
        ).order_by(Diary.diary_date.asc()).all()
        
        trend = [{"date": d.diary_date, "mood": d.mood} for d in diaries]
        
        logger.debug(f"心情趋势数据: {len(trend)} 条记录")
        return trend
