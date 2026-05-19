"""
心情日记路由模块

该模块提供日记管理相关的API接口，包括：
- 获取日记列表
- 获取单个日记详情
- 按日期获取日记
- 创建/删除日记
- 获取月度日记列表
- 获取心情趋势

所有接口均需要用户登录
"""

import logging
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List
from datetime import date
from app.core.database import get_db
from app.routes.auth import get_current_active_user
from app.schemas.schemas import DiaryCreate, DiaryResponse
from app.services.diary_service import DiaryService

# 配置日志
logger = logging.getLogger(__name__)

# 创建路由实例
router = APIRouter(prefix="/diaries", tags=["心情日记"])


@router.get("", response_model=List[DiaryResponse])
def get_diaries(
    limit: int = Query(default=30, ge=1, le=100),
    current_user: dict = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    获取日记列表
    
    Args:
        limit: 返回数量限制（默认30，范围1-100）
        current_user: 当前登录用户
        db: 数据库会话
    
    Returns:
        List[DiaryResponse]: 日记列表（按日期倒序）
    """
    logger.info(f"获取日记列表: user_id={current_user.id}, limit={limit}")
    diaries = DiaryService.get_diaries_by_user(db, current_user.id, limit)
    logger.debug(f"查询到 {len(diaries)} 篇日记")
    return [DiaryResponse.model_validate(d) for d in diaries]


@router.get("/{diary_id}", response_model=DiaryResponse)
def get_diary(
    diary_id: int,
    current_user: dict = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    获取单个日记详情
    
    Args:
        diary_id: 日记ID
        current_user: 当前登录用户
        db: 数据库会话
    
    Returns:
        DiaryResponse: 日记详情
    
    Raises:
        HTTPException: 日记不存在时抛出
    """
    logger.info(f"获取日记详情: user_id={current_user.id}, diary_id={diary_id}")
    diary = DiaryService.get_diary_by_id(db, diary_id, current_user.id)
    if not diary:
        logger.warning(f"日记不存在: user_id={current_user.id}, diary_id={diary_id}")
        raise HTTPException(status_code=404, detail="日记不存在")
    return DiaryResponse.model_validate(diary)


@router.get("/date/{diary_date}", response_model=DiaryResponse)
def get_diary_by_date(
    diary_date: str,
    current_user: dict = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    按日期获取日记
    
    Args:
        diary_date: 日期（格式：YYYY-MM-DD）
        current_user: 当前登录用户
        db: 数据库会话
    
    Returns:
        DiaryResponse: 指定日期的日记
    
    Raises:
        HTTPException: 当日日记不存在时抛出
    """
    logger.info(f"按日期获取日记: user_id={current_user.id}, date={diary_date}")
    diary = DiaryService.get_diary_by_date(db, current_user.id, diary_date)
    if not diary:
        logger.warning(f"当日日记不存在: user_id={current_user.id}, date={diary_date}")
        raise HTTPException(status_code=404, detail="当日日记不存在")
    return DiaryResponse.model_validate(diary)


@router.post("", response_model=DiaryResponse)
def create_diary(
    diary_data: DiaryCreate,
    current_user: dict = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    创建日记
    
    Args:
        diary_data: 日记创建数据（心情、内容、日期）
        current_user: 当前登录用户
        db: 数据库会话
    
    Returns:
        DiaryResponse: 创建的日记
    """
    logger.info(f"创建日记: user_id={current_user.id}, mood={diary_data.mood}")
    diary = DiaryService.create_diary(db, current_user.id, diary_data)
    logger.info(f"日记创建成功: diary_id={diary.id}")
    return DiaryResponse.model_validate(diary)


@router.delete("/{diary_id}")
def delete_diary(
    diary_id: int,
    current_user: dict = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    删除日记
    
    Args:
        diary_id: 日记ID
        current_user: 当前登录用户
        db: 数据库会话
    
    Returns:
        dict: 包含删除成功消息
    
    Raises:
        HTTPException: 日记不存在时抛出
    """
    logger.info(f"删除日记: user_id={current_user.id}, diary_id={diary_id}")
    success = DiaryService.delete_diary(db, diary_id, current_user.id)
    if not success:
        logger.warning(f"删除失败，日记不存在: user_id={current_user.id}, diary_id={diary_id}")
        raise HTTPException(status_code=404, detail="日记不存在")
    logger.info(f"日记删除成功: diary_id={diary_id}")
    return {"message": "删除成功"}


@router.get("/month/{year}/{month}", response_model=List[DiaryResponse])
def get_monthly_diaries(
    year: int,
    month: int,
    current_user: dict = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    获取月度日记列表
    
    Args:
        year: 年份
        month: 月份
        current_user: 当前登录用户
        db: 数据库会话
    
    Returns:
        List[DiaryResponse]: 指定月份的日记列表
    """
    logger.info(f"获取月度日记: user_id={current_user.id}, {year}-{month}")
    diaries = DiaryService.get_diaries_by_month(db, current_user.id, year, month)
    logger.debug(f"查询到 {len(diaries)} 篇日记")
    return [DiaryResponse.model_validate(d) for d in diaries]


@router.get("/trend/mood")
def get_mood_trend(
    days: int = Query(default=30, ge=7, le=365),
    current_user: dict = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    获取心情趋势
    
    Args:
        days: 统计天数（默认30天，范围7-365天）
        current_user: 当前登录用户
        db: 数据库会话
    
    Returns:
        dict: 包含心情趋势数据
    """
    logger.info(f"获取心情趋势: user_id={current_user.id}, days={days}")
    trend = DiaryService.get_mood_trend(db, current_user.id, days)
    logger.debug(f"趋势数据: {len(trend)} 天")
    return {"trend": trend}
