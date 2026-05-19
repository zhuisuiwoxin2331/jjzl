"""
待办服务模块

该模块提供待办事项相关的业务逻辑，包括：
- 待办CRUD操作
- 待办完成/取消完成
- 按分类查询待办
- 待办统计

所有方法均为静态方法，通过数据库会话进行操作
"""

import logging
from sqlalchemy.orm import Session
from sqlalchemy import and_, func
from typing import List, Optional
from datetime import datetime
from app.models.models import Todo, TodoPriority
from app.schemas.schemas import TodoCreate, TodoUpdate

# 配置日志
logger = logging.getLogger(__name__)


class TodoService:
    """
    待办服务类
    
    提供待办事项管理相关的所有业务逻辑方法
    """
    
    @staticmethod
    def get_todos_by_user(db: Session, user_id: int, include_completed: bool = True) -> List[Todo]:
        """
        获取用户的待办列表
        
        排序规则：未完成优先，按优先级降序，按创建时间降序
        
        Args:
            db: 数据库会话
            user_id: 用户ID
            include_completed: 是否包含已完成的待办
        
        Returns:
            List[Todo]: 待办列表
        """
        logger.debug(f"获取待办列表: user_id={user_id}, include_completed={include_completed}")
        
        query = db.query(Todo).filter(Todo.user_id == user_id)
        
        if not include_completed:
            query = query.filter(Todo.is_completed == False)
        
        return query.order_by(
            Todo.is_completed.asc(),
            Todo.priority.desc(),
            Todo.created_at.desc()
        ).all()

    @staticmethod
    def get_todo_by_id(db: Session, todo_id: int, user_id: int) -> Optional[Todo]:
        """
        根据ID获取待办（验证用户权限）
        
        Args:
            db: 数据库会话
            todo_id: 待办ID
            user_id: 用户ID
        
        Returns:
            Optional[Todo]: 待办对象，如果不存在或无权限返回None
        """
        logger.debug(f"获取待办详情: todo_id={todo_id}, user_id={user_id}")
        
        return db.query(Todo).filter(
            and_(Todo.id == todo_id, Todo.user_id == user_id)
        ).first()

    @staticmethod
    def create_todo(db: Session, user_id: int, todo_data: TodoCreate) -> Todo:
        """
        创建新待办
        
        Args:
            db: 数据库会话
            user_id: 用户ID
            todo_data: 待办创建数据
        
        Returns:
            Todo: 创建的待办对象
        """
        logger.info(f"创建待办: user_id={user_id}, title={todo_data.title}")
        
        db_todo = Todo(
            user_id=user_id,
            title=todo_data.title,
            description=todo_data.description,
            priority=todo_data.priority,
            category=todo_data.category
        )
        
        db.add(db_todo)
        db.commit()
        db.refresh(db_todo)
        
        logger.info(f"待办创建成功: todo_id={db_todo.id}")
        return db_todo

    @staticmethod
    def update_todo(db: Session, todo_id: int, user_id: int, todo_data: TodoUpdate) -> Optional[Todo]:
        """
        更新待办信息
        
        如果更新完成状态，自动设置完成时间
        
        Args:
            db: 数据库会话
            todo_id: 待办ID
            user_id: 用户ID
            todo_data: 待办更新数据
        
        Returns:
            Optional[Todo]: 更新后的待办对象，如果不存在返回None
        """
        logger.info(f"更新待办: todo_id={todo_id}, user_id={user_id}")
        
        db_todo = TodoService.get_todo_by_id(db, todo_id, user_id)
        if not db_todo:
            logger.warning(f"待办不存在: todo_id={todo_id}")
            return None
        
        update_data = todo_data.model_dump(exclude_unset=True)
        
        # 如果更新完成状态，设置完成时间
        if 'is_completed' in update_data:
            if update_data['is_completed']:
                db_todo.completed_at = datetime.utcnow()
            else:
                db_todo.completed_at = None
        
        for key, value in update_data.items():
            setattr(db_todo, key, value)
        
        db.commit()
        db.refresh(db_todo)
        
        logger.info(f"待办更新成功: todo_id={todo_id}")
        return db_todo

    @staticmethod
    def delete_todo(db: Session, todo_id: int, user_id: int) -> bool:
        """
        删除待办
        
        Args:
            db: 数据库会话
            todo_id: 待办ID
            user_id: 用户ID
        
        Returns:
            bool: 删除是否成功
        """
        logger.info(f"删除待办: todo_id={todo_id}, user_id={user_id}")
        
        db_todo = TodoService.get_todo_by_id(db, todo_id, user_id)
        if not db_todo:
            logger.warning(f"删除失败，待办不存在: todo_id={todo_id}")
            return False
        
        db.delete(db_todo)
        db.commit()
        
        logger.info(f"待办删除成功: todo_id={todo_id}")
        return True

    @staticmethod
    def complete_todo(db: Session, todo_id: int, user_id: int) -> Optional[Todo]:
        """
        完成待办
        
        快捷方法，调用update_todo设置is_completed=True
        
        Args:
            db: 数据库会话
            todo_id: 待办ID
            user_id: 用户ID
        
        Returns:
            Optional[Todo]: 更新后的待办对象，如果不存在返回None
        """
        logger.info(f"完成待办: todo_id={todo_id}, user_id={user_id}")
        return TodoService.update_todo(db, todo_id, user_id, TodoUpdate(is_completed=True))

    @staticmethod
    def get_todos_by_category(db: Session, user_id: int, category: str) -> List[Todo]:
        """
        按分类获取待办列表
        
        Args:
            db: 数据库会话
            user_id: 用户ID
            category: 分类名称
        
        Returns:
            List[Todo]: 待办列表（按创建时间倒序）
        """
        logger.debug(f"按分类获取待办: user_id={user_id}, category={category}")
        
        return db.query(Todo).filter(
            and_(Todo.user_id == user_id, Todo.category == category)
        ).order_by(Todo.created_at.desc()).all()

    @staticmethod
    def count_todos(db: Session, user_id: int) -> int:
        """
        获取用户待办总数
        
        Args:
            db: 数据库会话
            user_id: 用户ID
        
        Returns:
            int: 待办总数
        """
        logger.debug(f"统计待办总数: user_id={user_id}")
        return db.query(func.count(Todo.id)).filter(Todo.user_id == user_id).scalar()

    @staticmethod
    def count_completed_todos(db: Session, user_id: int) -> int:
        """
        获取用户已完成待办数
        
        Args:
            db: 数据库会话
            user_id: 用户ID
        
        Returns:
            int: 已完成待办数
        """
        logger.debug(f"统计已完成待办: user_id={user_id}")
        
        return db.query(func.count(Todo.id)).filter(
            and_(Todo.user_id == user_id, Todo.is_completed == True)
        ).scalar()
