"""
管理端路由模块

该模块提供管理员专用的API接口，包括：
- 用户管理（列表、统计、禁用/启用、删除）
- 仪表盘统计
- 习惯模板管理（增删改查）
- 用户行为追踪（登录状态、打卡记录、待办状态、日记记录）
- 数据筛选与导出功能

所有接口均需要管理员权限
"""

import logging
import csv
import os
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from sqlalchemy import func, or_
from typing import List, Optional
from datetime import date, timedelta
from app.core.database import get_db
from app.routes.auth import get_current_active_user
from app.schemas.schemas import (
    UserResponse, DashboardStats, HabitTemplateCreate, HabitTemplateUpdate, HabitTemplateResponse,
    UserDailyActivity, UserLoginDetail, UserCheckinDetail, UserTodoDetail, UserDiaryDetail,
    UserActivityResponse
)
from app.services.user_service import UserService
from app.models.models import User, Checkin, Habit, Todo, Diary, UserRole, HabitTemplate
from app.models.logs import SystemLog, OperationCategory

# 配置日志
logger = logging.getLogger(__name__)

# 创建路由实例
router = APIRouter(prefix="/admin", tags=["管理端"])


def require_admin(current_user: dict = Depends(get_current_active_user)) -> dict:
    """
    管理员权限验证（依赖注入函数）
    
    确保当前用户具有管理员角色
    
    Args:
        current_user: 当前登录用户
    
    Returns:
        dict: 当前管理员用户
    
    Raises:
        HTTPException: 用户无管理员权限时抛出
    """
    logger.debug(f"管理员权限验证: user_id={current_user.id}, role={current_user.role}")
    
    if current_user.role != UserRole.ADMIN:
        logger.warning(f"无管理员权限: user_id={current_user.id}")
        raise HTTPException(status_code=403, detail="需要管理员权限")
    
    return current_user


@router.get("/users", response_model=List[UserResponse])
def get_all_users(
    skip: int = 0,
    limit: int = 100,
    admin: dict = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """
    获取所有用户列表（管理员专用）
    
    Args:
        skip: 跳过数量
        limit: 返回数量限制
        admin: 当前管理员用户
        db: 数据库会话
    
    Returns:
        List[UserResponse]: 用户列表
    """
    logger.info(f"管理员获取用户列表: skip={skip}, limit={limit}")
    users = UserService.get_all_users(db, skip, limit)
    logger.debug(f"查询到 {len(users)} 个用户")
    return [UserResponse.model_validate(u) for u in users]


@router.get("/users/count")
def count_users(admin: dict = Depends(require_admin), db: Session = Depends(get_db)):
    """
    获取用户总数（管理员专用）
    
    Args:
        admin: 当前管理员用户
        db: 数据库会话
    
    Returns:
        dict: 包含用户总数
    """
    logger.info("管理员获取用户总数")
    count = UserService.count_users(db)
    return {"count": count}


@router.put("/users/{user_id}/toggle-active")
def toggle_user_active(
    user_id: int,
    admin: dict = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """
    切换用户启用/禁用状态（管理员专用）
    
    Args:
        user_id: 用户ID
        admin: 当前管理员用户
        db: 数据库会话
    
    Returns:
        dict: 包含用户当前状态
    
    Raises:
        HTTPException: 用户不存在或尝试禁用管理员时抛出
    """
    logger.info(f"管理员切换用户状态: user_id={user_id}")
    
    user = UserService.get_user_by_id(db, user_id)
    if not user:
        logger.warning(f"用户不存在: user_id={user_id}")
        raise HTTPException(status_code=404, detail="用户不存在")
    
    if user.role == UserRole.ADMIN:
        logger.warning(f"尝试禁用管理员账号: user_id={user_id}")
        raise HTTPException(status_code=400, detail="无法禁用管理员账号")
    
    user.is_active = not user.is_active
    db.commit()
    
    logger.info(f"用户状态已更新: user_id={user_id}, is_active={user.is_active}")
    return {"is_active": user.is_active}


@router.delete("/users/{user_id}")
def delete_user(
    user_id: int,
    admin: dict = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """删除用户（管理员专用）"""
    logger.info(f"管理员删除用户: user_id={user_id}")

    user = UserService.get_user_by_id(db, user_id)
    if not user:
        logger.warning(f"用户不存在: user_id={user_id}")
        raise HTTPException(status_code=404, detail="用户不存在")

    if user.role == UserRole.ADMIN:
        logger.warning(f"尝试删除管理员账号: user_id={user_id}")
        raise HTTPException(status_code=400, detail="无法删除管理员账号")

    if user.id == admin.id:
        logger.warning(f"尝试删除自己: user_id={user_id}")
        raise HTTPException(status_code=400, detail="无法删除自己的账号")

    try:
        # 直接删除用户，数据库会自动级联删除关联记录
        db.delete(user)
        db.commit()
        logger.info(f"用户已删除: user_id={user_id}")
        return {"message": "删除成功"}
    except Exception as e:
        db.rollback()
        logger.error(f"删除用户失败: user_id={user_id}, error={str(e)}")
        raise HTTPException(status_code=500, detail=f"删除失败: {str(e)}")


@router.get("/dashboard/stats", response_model=DashboardStats)
def get_dashboard_stats(
    admin: dict = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """
    获取仪表盘统计数据（管理员专用）
    
    返回平台整体运营数据，包括：
    - 总用户数
    - 今日活跃用户数
    - 今日打卡率
    - 今日打卡总数
    - 习惯分布
    - 7日打卡趋势
    
    Args:
        admin: 当前管理员用户
        db: 数据库会话
    
    Returns:
        DashboardStats: 仪表盘统计数据
    """
    logger.info("管理员获取仪表盘统计")
    
    # 总用户数
    total_users = UserService.count_users(db)
    
    # 今日活跃用户数
    today_active = UserService.count_today_active_users(db)
    
    # 今日打卡总数
    today = date.today().isoformat()
    total_checkins_today = db.query(func.count(Checkin.id)).filter(
        Checkin.checkin_date == today
    ).scalar()
    
    # 计算打卡率
    habits = db.query(Habit).filter(Habit.is_active == True).all()
    total_users_actual = max(1, total_users)
    checkin_rate = round(total_checkins_today / (total_users_actual * len(habits)) * 100, 1) if habits else 0
    
    # 习惯分布（打卡次数前5的习惯）
    habit_counts = db.query(
        Habit.name,
        func.count(Checkin.id).label("count")
    ).join(Checkin).group_by(Habit.name).order_by(func.count(Checkin.id).desc()).limit(5).all()
    habits_distribution = {h.name: h.count for h in habit_counts}
    
    # 7日打卡趋势
    trend = []
    for i in range(6, -1, -1):
        d = date.today() - timedelta(days=i)
        count = db.query(func.count(Checkin.id)).filter(
            Checkin.checkin_date == d.isoformat()
        ).scalar()
        trend.append({"date": d.isoformat(), "count": count})
    
    logger.debug(f"仪表盘统计完成: total_users={total_users}, today_active={today_active}")
    
    return DashboardStats(
        total_users=total_users,
        today_active_users=today_active,
        today_checkin_rate=checkin_rate,
        total_checkins=total_checkins_today,
        habits_distribution=habits_distribution,
        checkin_trend=trend
    )


@router.get("/habits/templates", response_model=List[HabitTemplateResponse])
def get_habit_templates(
    admin: dict = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """
    获取习惯模板列表（管理员专用）
    
    Args:
        admin: 当前管理员用户
        db: 数据库会话
    
    Returns:
        List[HabitTemplateResponse]: 习惯模板列表
    """
    logger.info("管理员获取习惯模板列表")
    templates = db.query(HabitTemplate).filter(HabitTemplate.is_active == True).all()
    logger.debug(f"查询到 {len(templates)} 个模板")
    return [HabitTemplateResponse.model_validate(t) for t in templates]


@router.post("/habits/templates", response_model=HabitTemplateResponse)
def create_habit_template(
    template_data: HabitTemplateCreate,
    admin: dict = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """
    创建习惯模板（管理员专用）
    
    Args:
        template_data: 模板创建数据
        admin: 当前管理员用户
        db: 数据库会话
    
    Returns:
        HabitTemplateResponse: 创建的模板
    """
    logger.info(f"管理员创建习惯模板: name={template_data.name}")
    
    template = HabitTemplate(
        name=template_data.name,
        icon=template_data.icon,
        color=template_data.color,
        frequency=template_data.frequency
    )
    db.add(template)
    db.commit()
    db.refresh(template)
    
    logger.info(f"习惯模板创建成功: template_id={template.id}")
    return HabitTemplateResponse.model_validate(template)


@router.put("/habits/templates/{template_id}", response_model=HabitTemplateResponse)
def update_habit_template(
    template_id: int,
    template_data: HabitTemplateUpdate,
    admin: dict = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """
    更新习惯模板（管理员专用）
    
    Args:
        template_id: 模板ID
        template_data: 模板更新数据
        admin: 当前管理员用户
        db: 数据库会话
    
    Returns:
        HabitTemplateResponse: 更新后的模板
    
    Raises:
        HTTPException: 模板不存在时抛出
    """
    logger.info(f"管理员更新习惯模板: template_id={template_id}")
    
    template = db.query(HabitTemplate).filter(HabitTemplate.id == template_id).first()
    if not template:
        logger.warning(f"模板不存在: template_id={template_id}")
        raise HTTPException(status_code=404, detail="模板不存在")
    
    template.name = template_data.name
    template.icon = template_data.icon
    template.color = template_data.color
    template.frequency = template_data.frequency
    db.commit()
    db.refresh(template)
    
    logger.info(f"习惯模板更新成功: template_id={template.id}")
    return HabitTemplateResponse.model_validate(template)


@router.delete("/habits/templates/{template_id}")
def delete_habit_template(
    template_id: int,
    admin: dict = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """
    删除习惯模板（管理员专用）
    
    Args:
        template_id: 模板ID
        admin: 当前管理员用户
        db: 数据库会话
    
    Returns:
        dict: 包含删除成功消息
    
    Raises:
        HTTPException: 模板不存在时抛出
    """
    logger.info(f"管理员删除习惯模板: template_id={template_id}")
    
    template = db.query(HabitTemplate).filter(HabitTemplate.id == template_id).first()
    if not template:
        logger.warning(f"模板不存在: template_id={template_id}")
        raise HTTPException(status_code=404, detail="模板不存在")
    
    db.delete(template)
    db.commit()
    
    logger.info(f"习惯模板删除成功: template_id={template_id}")
    return {"message": "删除成功"}


# ==================== 用户行为追踪相关接口 ====================

def get_user_today_login_info(user_id: int, db: Session, target_date: str) -> UserLoginDetail:
    """
    获取用户指定日期的登录信息
    
    Args:
        user_id: 用户ID
        db: 数据库会话
        target_date: 目标日期（格式：YYYY-MM-DD）
    
    Returns:
        UserLoginDetail: 用户登录详情
    """
    # 查询当天的登录日志
    login_log = db.query(SystemLog).filter(
        SystemLog.user_id == user_id,
        SystemLog.operation_category == OperationCategory.LOGIN,
        func.date(SystemLog.created_at) == target_date
    ).order_by(SystemLog.created_at.desc()).first()
    
    if login_log:
        return UserLoginDetail(
            login_time=login_log.created_at,
            ip_address=login_log.ip_address,
            device_type=login_log.device_type,
            login_status="online"
        )
    
    return UserLoginDetail(login_status="offline")


def get_user_today_checkins(user_id: int, db: Session, target_date: str) -> List[UserCheckinDetail]:
    """
    获取用户指定日期的打卡记录
    
    Args:
        user_id: 用户ID
        db: 数据库会话
        target_date: 目标日期（格式：YYYY-MM-DD）
    
    Returns:
        List[UserCheckinDetail]: 打卡记录列表
    """
    checkins = db.query(Checkin, Habit).join(
        Habit, Checkin.habit_id == Habit.id
    ).filter(
        Checkin.user_id == user_id,
        Checkin.checkin_date == target_date
    ).order_by(Checkin.checkin_time).all()
    
    result = []
    for checkin, habit in checkins:
        # 检查是否为重复打卡
        is_duplicate = db.query(Checkin).filter(
            Checkin.habit_id == habit.id,
            Checkin.user_id == user_id,
            Checkin.checkin_date == target_date,
            Checkin.id < checkin.id
        ).count() > 0
        
        result.append(UserCheckinDetail(
            id=checkin.id,
            habit_name=habit.name,
            habit_icon=habit.icon,
            checkin_date=checkin.checkin_date,
            checkin_time=checkin.checkin_time,
            checkin_type="normal",
            checkin_result="duplicate" if is_duplicate else "success"
        ))
    
    return result


def get_user_today_todos(user_id: int, db: Session) -> tuple:
    """
    获取用户当天的待办事项（区分已完成和未完成）
    
    Args:
        user_id: 用户ID
        db: 数据库会话
    
    Returns:
        tuple: (已完成待办列表, 未完成待办列表)
    """
    today = date.today().isoformat()
    
    todos = db.query(Todo).filter(
        Todo.user_id == user_id
    ).order_by(Todo.priority.desc(), Todo.created_at).all()
    
    completed = []
    incomplete = []
    
    for todo in todos:
        todo_detail = UserTodoDetail(
            id=todo.id,
            title=todo.title,
            description=todo.description,
            priority=todo.priority,
            is_completed=todo.is_completed,
            completed_at=todo.completed_at,
            created_at=todo.created_at
        )
        
        if todo.is_completed:
            completed.append(todo_detail)
        else:
            incomplete.append(todo_detail)
    
    return completed, incomplete


def get_user_today_diaries(user_id: int, db: Session, target_date: str) -> List[UserDiaryDetail]:
    """
    获取用户指定日期的日记记录
    
    Args:
        user_id: 用户ID
        db: 数据库会话
        target_date: 目标日期（格式：YYYY-MM-DD）
    
    Returns:
        List[UserDiaryDetail]: 日记记录列表
    """
    diaries = db.query(Diary).filter(
        Diary.user_id == user_id,
        Diary.diary_date == target_date
    ).order_by(Diary.created_at).all()
    
    result = []
    for diary in diaries:
        # 生成内容摘要（前50个字符）
        content_summary = diary.content[:50] + "..." if len(diary.content) > 50 else diary.content
        
        result.append(UserDiaryDetail(
            id=diary.id,
            diary_date=diary.diary_date,
            content=diary.content,
            content_summary=content_summary,
            mood=diary.mood,
            created_at=diary.created_at
        ))
    
    return result


@router.get("/users/activity", response_model=UserActivityResponse)
def get_users_activity(
    user_id: Optional[int] = Query(None, description="用户ID（可选）"),
    start_date: Optional[str] = Query(None, description="开始日期（格式：YYYY-MM-DD）"),
    end_date: Optional[str] = Query(None, description="结束日期（格式：YYYY-MM-DD）"),
    search_keyword: Optional[str] = Query(None, description="搜索关键词（手机号或昵称）"),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    admin: dict = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """
    获取用户行为活动数据（管理员专用）
    
    支持按用户ID、时间范围筛选，支持关键词搜索
    
    Args:
        user_id: 用户ID（可选）
        start_date: 开始日期（可选）
        end_date: 结束日期（可选）
        search_keyword: 搜索关键词（手机号或昵称，可选）
        skip: 跳过数量
        limit: 返回数量限制
        admin: 当前管理员用户
        db: 数据库会话
    
    Returns:
        UserActivityResponse: 用户活动响应
    """
    logger.info(f"管理员查询用户活动数据: user_id={user_id}, start_date={start_date}, end_date={end_date}")
    
    # 默认查询当天数据
    target_date = start_date if start_date else date.today().isoformat()
    
    # 构建用户查询条件
    query = db.query(User).filter(User.is_active == True)
    
    # 按用户ID筛选
    if user_id:
        query = query.filter(User.id == user_id)
    
    # 按关键词搜索（手机号或昵称）
    if search_keyword:
        query = query.filter(
            or_(
                User.phone.like(f"%{search_keyword}%"),
                User.nickname.like(f"%{search_keyword}%")
            )
        )
    
    # 获取用户总数（用于分页）
    total_users = query.count()
    
    # 分页查询
    users = query.offset(skip).limit(limit).all()
    
    # 构建活动数据
    activities = []
    for user in users:
        login_detail = get_user_today_login_info(user.id, db, target_date)
        checkins = get_user_today_checkins(user.id, db, target_date)
        completed_todos, incomplete_todos = get_user_today_todos(user.id, db)
        diaries = get_user_today_diaries(user.id, db, target_date)
        
        activities.append(UserDailyActivity(
            user_id=user.id,
            user_nickname=user.nickname or "",
            user_phone=user.phone or "",
            login_detail=login_detail,
            checkins=checkins,
            completed_todos=completed_todos,
            incomplete_todos=incomplete_todos,
            diaries=diaries
        ))
    
    logger.debug(f"查询到 {len(activities)} 个用户的活动数据")
    
    return UserActivityResponse(
        total_users=total_users,
        activities=activities
    )


@router.get("/users/{user_id}/daily-activity", response_model=UserDailyActivity)
def get_user_daily_activity(
    user_id: int,
    target_date: Optional[str] = Query(None, description="目标日期（格式：YYYY-MM-DD）"),
    admin: dict = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """
    获取单个用户的每日活动详情（管理员专用）
    
    Args:
        user_id: 用户ID
        target_date: 目标日期（可选，默认为今天）
        admin: 当前管理员用户
        db: 数据库会话
    
    Returns:
        UserDailyActivity: 用户每日活动详情
    
    Raises:
        HTTPException: 用户不存在时抛出
    """
    logger.info(f"管理员查询用户每日活动: user_id={user_id}, date={target_date}")
    
    user = UserService.get_user_by_id(db, user_id)
    if not user:
        logger.warning(f"用户不存在: user_id={user_id}")
        raise HTTPException(status_code=404, detail="用户不存在")
    
    # 默认查询当天数据
    date_str = target_date if target_date else date.today().isoformat()
    
    login_detail = get_user_today_login_info(user.id, db, date_str)
    checkins = get_user_today_checkins(user.id, db, date_str)
    completed_todos, incomplete_todos = get_user_today_todos(user.id, db)
    diaries = get_user_today_diaries(user.id, db, date_str)
    
    return UserDailyActivity(
        user_id=user.id,
        user_nickname=user.nickname or "",
        user_phone=user.phone or "",
        login_detail=login_detail,
        checkins=checkins,
        completed_todos=completed_todos,
        incomplete_todos=incomplete_todos,
        diaries=diaries
    )


@router.get("/users/activity/export")
def export_users_activity(
    user_id: Optional[int] = Query(None, description="用户ID（可选）"),
    start_date: Optional[str] = Query(None, description="开始日期（格式：YYYY-MM-DD）"),
    end_date: Optional[str] = Query(None, description="结束日期（格式：YYYY-MM-DD）"),
    search_keyword: Optional[str] = Query(None, description="搜索关键词（手机号或昵称）"),
    admin: dict = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """
    导出用户行为活动数据为CSV文件（管理员专用）
    
    Args:
        user_id: 用户ID（可选）
        start_date: 开始日期（可选）
        end_date: 结束日期（可选）
        search_keyword: 搜索关键词（手机号或昵称，可选）
        admin: 当前管理员用户
        db: 数据库会话
    
    Returns:
        FileResponse: CSV文件下载响应
    """
    logger.info(f"管理员导出用户活动数据: user_id={user_id}, start_date={start_date}, end_date={end_date}")
    
    # 默认查询当天数据
    target_date = start_date if start_date else date.today().isoformat()
    
    # 构建用户查询条件
    query = db.query(User).filter(User.is_active == True)
    
    if user_id:
        query = query.filter(User.id == user_id)
    
    if search_keyword:
        query = query.filter(
            or_(
                User.phone.like(f"%{search_keyword}%"),
                User.nickname.like(f"%{search_keyword}%")
            )
        )
    
    users = query.all()
    
    # 创建导出目录
    export_dir = os.path.join(os.path.dirname(__file__), "..", "exports")
    os.makedirs(export_dir, exist_ok=True)
    
    # 生成文件名
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"user_activity_{target_date}_{timestamp}.csv"
    filepath = os.path.join(export_dir, filename)
    
    # 写入CSV文件
    with open(filepath, "w", newline="", encoding="utf-8-sig") as csvfile:
        fieldnames = [
            "用户ID", "手机号", "昵称", "登录状态", "登录时间", "登录IP", "设备类型",
            "打卡数量", "已完成待办数", "未完成待办数", "日记数量"
        ]
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
        
        writer.writeheader()
        
        for user in users:
            login_detail = get_user_today_login_info(user.id, db, target_date)
            checkins = get_user_today_checkins(user.id, db, target_date)
            completed_todos, incomplete_todos = get_user_today_todos(user.id, db)
            diaries = get_user_today_diaries(user.id, db, target_date)
            
            writer.writerow({
                "用户ID": user.id,
                "手机号": user.phone or "",
                "昵称": user.nickname or "",
                "登录状态": login_detail.login_status,
                "登录时间": login_detail.login_time.strftime("%Y-%m-%d %H:%M:%S") if login_detail.login_time else "",
                "登录IP": login_detail.ip_address or "",
                "设备类型": login_detail.device_type or "",
                "打卡数量": len(checkins),
                "已完成待办数": len(completed_todos),
                "未完成待办数": len(incomplete_todos),
                "日记数量": len(diaries)
            })
    
    logger.info(f"用户活动数据导出成功: {filepath}")
    
    return FileResponse(
        filepath,
        media_type="text/csv",
        filename=filename,
        headers={"Content-Disposition": f"attachment; filename={filename}"}
    )
