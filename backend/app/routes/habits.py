"""
习惯打卡路由模块

该模块提供习惯管理和打卡相关的API接口，包括：
- 获取习惯列表
- 获取预设习惯
- 获取单个习惯详情
- 创建/更新/删除习惯
- 打卡/取消打卡
- 获取打卡日历
- 获取连续打卡天数和完成率

所有接口均需要用户登录
"""

import logging
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import date
from app.core.database import get_db
from app.routes.auth import get_current_active_user
from app.schemas.schemas import (
    HabitCreate, HabitUpdate, HabitResponse,
    CheckinCreate, CheckinResponse,
    HabitTemplateResponse
)
from app.models.models import HabitTemplate
from app.services.habit_service import HabitService

# 配置日志
logger = logging.getLogger(__name__)

# 创建路由实例
router = APIRouter(prefix="/habits", tags=["习惯打卡"])


@router.get("", response_model=List[HabitResponse])
def get_habits(
    include_inactive: bool = False,
    current_user: dict = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    获取用户习惯列表
    
    Args:
        include_inactive: 是否包含已禁用的习惯
        current_user: 当前登录用户
        db: 数据库会话
    
    Returns:
        List[HabitResponse]: 习惯列表
    """
    logger.info(f"获取用户习惯列表: user_id={current_user.id}, include_inactive={include_inactive}")
    habits = HabitService.get_habits_by_user(db, current_user.id, include_inactive)
    logger.debug(f"查询到 {len(habits)} 个习惯")
    return [HabitResponse.model_validate(h) for h in habits]


@router.get("/presets", response_model=List[HabitResponse])
def get_preset_habits(
    current_user: dict = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    获取用户的预设习惯列表
    
    预设习惯是用户注册时系统自动创建的习惯
    
    Args:
        current_user: 当前登录用户
        db: 数据库会话
    
    Returns:
        List[HabitResponse]: 预设习惯列表
    """
    logger.info(f"获取用户预设习惯: user_id={current_user.id}")
    habits = HabitService.get_habits_by_user(db, current_user.id)
    presets = [h for h in habits if h.is_preset]
    logger.debug(f"查询到 {len(presets)} 个预设习惯")
    return [HabitResponse.model_validate(h) for h in presets]


@router.get("/templates", response_model=List[HabitTemplateResponse])
def get_habit_templates(
    current_user: dict = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    获取习惯模板列表（用户可用）
    
    用户可以从模板快速创建习惯
    
    Args:
        current_user: 当前登录用户
        db: 数据库会话
    
    Returns:
        List[HabitTemplateResponse]: 习惯模板列表
    """
    logger.info(f"获取习惯模板列表: user_id={current_user.id}")
    templates = db.query(HabitTemplate).filter(HabitTemplate.is_active == True).all()
    logger.debug(f"查询到 {len(templates)} 个模板")
    return [HabitTemplateResponse.model_validate(t) for t in templates]


@router.get("/{habit_id}", response_model=HabitResponse)
def get_habit(
    habit_id: int,
    current_user: dict = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    获取单个习惯详情
    
    Args:
        habit_id: 习惯ID
        current_user: 当前登录用户
        db: 数据库会话
    
    Returns:
        HabitResponse: 习惯详情
    
    Raises:
        HTTPException: 习惯不存在时抛出
    """
    logger.info(f"获取习惯详情: user_id={current_user.id}, habit_id={habit_id}")
    habit = HabitService.get_habit_by_id(db, habit_id, current_user.id)
    if not habit:
        logger.warning(f"习惯不存在: user_id={current_user.id}, habit_id={habit_id}")
        raise HTTPException(status_code=404, detail="习惯不存在")
    return HabitResponse.model_validate(habit)


@router.post("", response_model=HabitResponse)
def create_habit(
    habit_data: HabitCreate,
    current_user: dict = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    创建新习惯
    
    Args:
        habit_data: 习惯创建数据
        current_user: 当前登录用户
        db: 数据库会话
    
    Returns:
        HabitResponse: 创建的习惯
    """
    logger.info(f"创建习惯: user_id={current_user.id}, name={habit_data.name}")
    habit = HabitService.create_habit(db, current_user.id, habit_data)
    logger.info(f"习惯创建成功: habit_id={habit.id}")
    return HabitResponse.model_validate(habit)


@router.put("/{habit_id}", response_model=HabitResponse)
def update_habit(
    habit_id: int,
    habit_data: HabitUpdate,
    current_user: dict = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    更新习惯信息
    
    Args:
        habit_id: 习惯ID
        habit_data: 习惯更新数据
        current_user: 当前登录用户
        db: 数据库会话
    
    Returns:
        HabitResponse: 更新后的习惯
    
    Raises:
        HTTPException: 习惯不存在时抛出
    """
    logger.info(f"更新习惯: user_id={current_user.id}, habit_id={habit_id}")
    habit = HabitService.update_habit(db, habit_id, current_user.id, habit_data)
    if not habit:
        logger.warning(f"更新失败，习惯不存在: user_id={current_user.id}, habit_id={habit_id}")
        raise HTTPException(status_code=404, detail="习惯不存在")
    logger.info(f"习惯更新成功: habit_id={habit.id}")
    return HabitResponse.model_validate(habit)


@router.delete("/{habit_id}")
def delete_habit(
    habit_id: int,
    current_user: dict = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    删除习惯
    
    Args:
        habit_id: 习惯ID
        current_user: 当前登录用户
        db: 数据库会话
    
    Returns:
        dict: 包含删除成功消息
    
    Raises:
        HTTPException: 习惯不存在时抛出
    """
    logger.info(f"删除习惯: user_id={current_user.id}, habit_id={habit_id}")
    success = HabitService.delete_habit(db, habit_id, current_user.id)
    if not success:
        logger.warning(f"删除失败，习惯不存在: user_id={current_user.id}, habit_id={habit_id}")
        raise HTTPException(status_code=404, detail="习惯不存在")
    logger.info(f"习惯删除成功: habit_id={habit_id}")
    return {"message": "删除成功"}


@router.get("/{habit_id}/streak")
def get_habit_streak(
    habit_id: int,
    current_user: dict = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    获取习惯的连续打卡天数
    
    Args:
        habit_id: 习惯ID
        current_user: 当前登录用户
        db: 数据库会话
    
    Returns:
        dict: 包含当前连续天数和最长连续天数
    
    Raises:
        HTTPException: 习惯不存在时抛出
    """
    logger.info(f"获取习惯连续打卡天数: user_id={current_user.id}, habit_id={habit_id}")
    habit = HabitService.get_habit_by_id(db, habit_id, current_user.id)
    if not habit:
        logger.warning(f"习惯不存在: user_id={current_user.id}, habit_id={habit_id}")
        raise HTTPException(status_code=404, detail="习惯不存在")
    
    current_streak = HabitService.calculate_streak(db, current_user.id, habit_id)
    longest_streak = HabitService.get_longest_streak(db, current_user.id, habit_id)
    
    logger.debug(f"连续天数查询结果: current={current_streak}, longest={longest_streak}")
    
    return {
        "current_streak": current_streak,
        "longest_streak": longest_streak
    }


@router.get("/{habit_id}/calendar/{year}/{month}")
def get_calendar(
    habit_id: int,
    year: int,
    month: int,
    current_user: dict = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    获取习惯的月度打卡日历
    
    Args:
        habit_id: 习惯ID
        year: 年份
        month: 月份
        current_user: 当前登录用户
        db: 数据库会话
    
    Returns:
        dict: 包含日历数据
    
    Raises:
        HTTPException: 习惯不存在时抛出
    """
    logger.info(f"获取习惯日历: user_id={current_user.id}, habit_id={habit_id}, {year}-{month}")
    habit = HabitService.get_habit_by_id(db, habit_id, current_user.id)
    if not habit:
        logger.warning(f"习惯不存在: user_id={current_user.id}, habit_id={habit_id}")
        raise HTTPException(status_code=404, detail="习惯不存在")
    
    calendar = HabitService.get_checkin_calendar(db, current_user.id, habit_id, year, month)
    logger.debug(f"日历数据: {len(calendar)} 天已打卡")
    
    return {"calendar": calendar}


@router.get("/{habit_id}/completion-rate")
def get_completion_rate(
    habit_id: int,
    days: int = Query(default=30, ge=7, le=365),
    current_user: dict = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    获取习惯的完成率
    
    Args:
        habit_id: 习惯ID
        days: 统计天数（默认30天，范围7-365天）
        current_user: 当前登录用户
        db: 数据库会话
    
    Returns:
        dict: 包含完成率
    
    Raises:
        HTTPException: 习惯不存在时抛出
    """
    logger.info(f"获取习惯完成率: user_id={current_user.id}, habit_id={habit_id}, days={days}")
    habit = HabitService.get_habit_by_id(db, habit_id, current_user.id)
    if not habit:
        logger.warning(f"习惯不存在: user_id={current_user.id}, habit_id={habit_id}")
        raise HTTPException(status_code=404, detail="习惯不存在")
    
    rate = HabitService.get_completion_rate(db, current_user.id, habit_id, days)
    logger.debug(f"完成率: {rate}%")
    
    return {"completion_rate": rate}


@router.post("/checkin", response_model=CheckinResponse)
def checkin(
    checkin_data: CheckinCreate,
    current_user: dict = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """打卡接口"""
    logger.info(f"打卡请求: user_id={current_user.id}, habit_id={checkin_data.habit_id}")
    habit = HabitService.get_habit_by_id(db, checkin_data.habit_id, current_user.id)
    if not habit:
        logger.warning(f"打卡失败，习惯不存在: user_id={current_user.id}, habit_id={checkin_data.habit_id}")
        raise HTTPException(status_code=404, detail="习惯不存在")

    checkin_record, is_duplicate = HabitService.checkin(db, current_user.id, checkin_data.habit_id, checkin_data.checkin_date)
    logger.info(f"打卡成功: user_id={current_user.id}, habit_id={checkin_data.habit_id}, is_duplicate={is_duplicate}")

    response = CheckinResponse.model_validate(checkin_record)
    response.is_duplicate = is_duplicate
    return response


@router.delete("/checkin/{habit_id}/{checkin_date}")
def undo_checkin(
    habit_id: int,
    checkin_date: str,
    current_user: dict = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    取消打卡接口
    
    Args:
        habit_id: 习惯ID
        checkin_date: 打卡日期（格式：YYYY-MM-DD）
        current_user: 当前登录用户
        db: 数据库会话
    
    Returns:
        dict: 包含取消成功消息
    
    Raises:
        HTTPException: 习惯或打卡记录不存在时抛出
    """
    logger.info(f"取消打卡请求: user_id={current_user.id}, habit_id={habit_id}, date={checkin_date}")
    habit = HabitService.get_habit_by_id(db, habit_id, current_user.id)
    if not habit:
        logger.warning(f"取消打卡失败，习惯不存在: user_id={current_user.id}, habit_id={habit_id}")
        raise HTTPException(status_code=404, detail="习惯不存在")
    
    success = HabitService.undo_checkin(db, current_user.id, habit_id, checkin_date)
    if not success:
        logger.warning(f"取消打卡失败，记录不存在: user_id={current_user.id}, habit_id={habit_id}, date={checkin_date}")
        raise HTTPException(status_code=404, detail="打卡记录不存在")
    
    logger.info(f"取消打卡成功: user_id={current_user.id}, habit_id={habit_id}")
    return {"message": "取消打卡成功"}


@router.get("/today/checkins", response_model=List[CheckinResponse])
def get_today_checkins(
    current_user: dict = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    获取今日打卡记录
    
    Args:
        current_user: 当前登录用户
        db: 数据库会话
    
    Returns:
        List[CheckinResponse]: 今日打卡记录列表
    """
    logger.info(f"获取今日打卡记录: user_id={current_user.id}")
    today = date.today().isoformat()
    checkins = HabitService.get_checkins_by_date(db, current_user.id, today)
    logger.debug(f"今日打卡数: {len(checkins)}")
    return [CheckinResponse.model_validate(c) for c in checkins]



