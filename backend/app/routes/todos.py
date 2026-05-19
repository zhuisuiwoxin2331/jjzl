"""
待办清单路由模块

该模块提供待办事项管理相关的API接口，包括：
- 获取待办列表（支持按分类筛选）
- 获取单个待办详情
- 创建/更新/删除待办
- 完成待办

所有接口均需要用户登录
"""

import logging
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List
from app.core.database import get_db
from app.routes.auth import get_current_active_user
from app.schemas.schemas import TodoCreate, TodoUpdate, TodoResponse
from app.services.todo_service import TodoService

# 配置日志
logger = logging.getLogger(__name__)

# 创建路由实例
router = APIRouter(prefix="/todos", tags=["待办清单"])


@router.get("", response_model=List[TodoResponse])
def get_todos(
    include_completed: bool = Query(default=True),
    category: str = None,
    current_user: dict = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    获取待办列表
    
    Args:
        include_completed: 是否包含已完成的待办（默认包含）
        category: 按分类筛选（可选）
        current_user: 当前登录用户
        db: 数据库会话
    
    Returns:
        List[TodoResponse]: 待办列表
    """
    logger.info(f"获取待办列表: user_id={current_user.id}, include_completed={include_completed}, category={category}")
    
    if category:
        todos = TodoService.get_todos_by_category(db, current_user.id, category)
    else:
        todos = TodoService.get_todos_by_user(db, current_user.id, include_completed)
    
    logger.debug(f"查询到 {len(todos)} 个待办")
    return [TodoResponse.model_validate(t) for t in todos]


@router.get("/{todo_id}", response_model=TodoResponse)
def get_todo(
    todo_id: int,
    current_user: dict = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    获取单个待办详情
    
    Args:
        todo_id: 待办ID
        current_user: 当前登录用户
        db: 数据库会话
    
    Returns:
        TodoResponse: 待办详情
    
    Raises:
        HTTPException: 待办不存在时抛出
    """
    logger.info(f"获取待办详情: user_id={current_user.id}, todo_id={todo_id}")
    todo = TodoService.get_todo_by_id(db, todo_id, current_user.id)
    if not todo:
        logger.warning(f"待办不存在: user_id={current_user.id}, todo_id={todo_id}")
        raise HTTPException(status_code=404, detail="待办不存在")
    return TodoResponse.model_validate(todo)


@router.post("", response_model=TodoResponse)
def create_todo(
    todo_data: TodoCreate,
    current_user: dict = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    创建新待办
    
    Args:
        todo_data: 待办创建数据
        current_user: 当前登录用户
        db: 数据库会话
    
    Returns:
        TodoResponse: 创建的待办
    """
    logger.info(f"创建待办: user_id={current_user.id}, title={todo_data.title}")
    todo = TodoService.create_todo(db, current_user.id, todo_data)
    logger.info(f"待办创建成功: todo_id={todo.id}")
    return TodoResponse.model_validate(todo)


@router.put("/{todo_id}", response_model=TodoResponse)
def update_todo(
    todo_id: int,
    todo_data: TodoUpdate,
    current_user: dict = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    更新待办信息
    
    Args:
        todo_id: 待办ID
        todo_data: 待办更新数据
        current_user: 当前登录用户
        db: 数据库会话
    
    Returns:
        TodoResponse: 更新后的待办
    
    Raises:
        HTTPException: 待办不存在时抛出
    """
    logger.info(f"更新待办: user_id={current_user.id}, todo_id={todo_id}")
    todo = TodoService.update_todo(db, todo_id, current_user.id, todo_data)
    if not todo:
        logger.warning(f"更新失败，待办不存在: user_id={current_user.id}, todo_id={todo_id}")
        raise HTTPException(status_code=404, detail="待办不存在")
    logger.info(f"待办更新成功: todo_id={todo.id}")
    return TodoResponse.model_validate(todo)


@router.delete("/{todo_id}")
def delete_todo(
    todo_id: int,
    current_user: dict = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    删除待办
    
    Args:
        todo_id: 待办ID
        current_user: 当前登录用户
        db: 数据库会话
    
    Returns:
        dict: 包含删除成功消息
    
    Raises:
        HTTPException: 待办不存在时抛出
    """
    logger.info(f"删除待办: user_id={current_user.id}, todo_id={todo_id}")
    success = TodoService.delete_todo(db, todo_id, current_user.id)
    if not success:
        logger.warning(f"删除失败，待办不存在: user_id={current_user.id}, todo_id={todo_id}")
        raise HTTPException(status_code=404, detail="待办不存在")
    logger.info(f"待办删除成功: todo_id={todo_id}")
    return {"message": "删除成功"}


@router.post("/{todo_id}/complete", response_model=TodoResponse)
def complete_todo(
    todo_id: int,
    current_user: dict = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    完成待办
    
    Args:
        todo_id: 待办ID
        current_user: 当前登录用户
        db: 数据库会话
    
    Returns:
        TodoResponse: 更新后的待办（已完成状态）
    
    Raises:
        HTTPException: 待办不存在时抛出
    """
    logger.info(f"完成待办: user_id={current_user.id}, todo_id={todo_id}")
    todo = TodoService.complete_todo(db, todo_id, current_user.id)
    if not todo:
        logger.warning(f"完成失败，待办不存在: user_id={current_user.id}, todo_id={todo_id}")
        raise HTTPException(status_code=404, detail="待办不存在")
    logger.info(f"待办完成成功: todo_id={todo.id}")
    return TodoResponse.model_validate(todo)
