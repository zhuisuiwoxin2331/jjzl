"""
数据统计路由模块

该模块提供数据统计相关的API接口，包括：
- 获取用户概览统计（习惯数、今日打卡数、连续天数等）
- 获取各习惯完成率
- 获取打卡趋势

所有接口均需要用户登录
"""

import logging
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import List
from datetime import date, timedelta
from app.core.database import get_db
from app.routes.auth import get_current_active_user
from app.schemas.schemas import StatisticsResponse
from app.services.habit_service import HabitService
from app.services.todo_service import TodoService
from app.services.diary_service import DiaryService
from app.models.models import Checkin, Habit

# 配置日志
logger = logging.getLogger(__name__)

# 创建路由实例
router = APIRouter(prefix="/statistics", tags=["数据统计"])


@router.get("/overview", response_model=StatisticsResponse)
def get_overview(
    current_user: dict = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    获取用户数据概览
    
    返回用户的核心统计数据，包括：
    - 习惯总数
    - 今日打卡数
    - 当前连续天数
    - 最长连续天数
    - 总体完成率
    - 待办总数和已完成数
    - 日记总数
    
    Args:
        current_user: 当前登录用户
        db: 数据库会话
    
    Returns:
        StatisticsResponse: 用户数据概览
    """
    logger.info(f"获取用户数据概览: user_id={current_user.id}")
    
    # 获取用户习惯列表
    habits = HabitService.get_habits_by_user(db, current_user.id)
    total_habits = len(habits)
    
    # 获取今日打卡数
    today = date.today().isoformat()
    today_checkins = len(HabitService.get_checkins_by_date(db, current_user.id, today))
    
    # 计算连续天数
    current_streak = 0
    longest_streak = 0
    if habits:
        for habit in habits:
            streak = HabitService.calculate_streak(db, current_user.id, habit.id)
            longest = HabitService.get_longest_streak(db, current_user.id, habit.id)
            current_streak = max(current_streak, streak)
            longest_streak = max(longest_streak, longest)
    
    # 计算总体完成率
    completion_rate = 0.0
    if total_habits > 0:
        total_checkins = db.query(func.count(Checkin.id)).filter(
            Checkin.user_id == current_user.id
        ).scalar()
        days_since_join = max(1, (date.today() - current_user.created_at.date()).days)
        expected = total_habits * days_since_join
        completion_rate = round(total_checkins / expected * 100, 1) if expected > 0 else 0.0
    
    # 获取待办和日记统计
    total_todos = TodoService.count_todos(db, current_user.id)
    completed_todos = TodoService.count_completed_todos(db, current_user.id)
    total_diaries = DiaryService.count_diaries(db, current_user.id)
    
    logger.debug(f"概览统计完成: habits={total_habits}, checkins={today_checkins}, streak={current_streak}")
    
    return StatisticsResponse(
        total_habits=total_habits,
        today_checkins=today_checkins,
        current_streak=current_streak,
        longest_streak=longest_streak,
        completion_rate=completion_rate,
        total_todos=total_todos,
        completed_todos=completed_todos,
        total_diaries=total_diaries
    )


@router.get("/habits/completion-rates")
def get_habits_completion_rates(
    days: int = Query(default=30, ge=7, le=365),
    current_user: dict = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    获取各习惯的完成率
    
    Args:
        days: 统计天数（默认30天，范围7-365天）
        current_user: 当前登录用户
        db: 数据库会话
    
    Returns:
        dict: 包含各习惯完成率的列表
    """
    logger.info(f"获取习惯完成率: user_id={current_user.id}, days={days}")
    
    habits = HabitService.get_habits_by_user(db, current_user.id)
    rates = []
    
    for habit in habits:
        rate = HabitService.get_completion_rate(db, current_user.id, habit.id, days)
        rates.append({
            "habit_id": habit.id,
            "habit_name": habit.name,
            "icon": habit.icon,
            "color": habit.color,
            "completion_rate": rate
        })
    
    logger.debug(f"完成率统计完成: {len(rates)} 个习惯")
    
    return {"habits": rates}


@router.get("/checkin/trend")
def get_checkin_trend(
    days: int = Query(default=7, ge=1, le=30),
    current_user: dict = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    获取打卡趋势
    
    返回最近N天的每日打卡数量
    
    Args:
        days: 统计天数（默认7天，范围1-30天）
        current_user: 当前登录用户
        db: 数据库会话
    
    Returns:
        dict: 包含打卡趋势数据
    """
    logger.info(f"获取打卡趋势: user_id={current_user.id}, days={days}")
    
    today = date.today()
    trend = []
    
    for i in range(days - 1, -1, -1):
        d = today - timedelta(days=i)
        checkin_date = d.isoformat()
        count = db.query(func.count(Checkin.id)).filter(
            Checkin.user_id == current_user.id,
            Checkin.checkin_date == checkin_date
        ).scalar()
        trend.append({
            "date": checkin_date,
            "count": count
        })
    
    logger.debug(f"趋势统计完成: {len(trend)} 天")
    
    return {"trend": trend}
