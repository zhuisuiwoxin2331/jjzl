"""
数据库初始化数据脚本

该脚本用于在数据库创建后初始化必要的基础数据，包括：
- 默认习惯模板
- 默认管理员用户（可选）

使用方法：
1. 在应用启动时调用 init_default_data()
2. 或通过命令行运行：python -m app.initial_data
"""

import logging
from sqlalchemy.orm import Session
from app.models.models import HabitTemplate, User, UserRole
from app.core.database import get_db

# 配置日志
logger = logging.getLogger(__name__)

# 默认习惯模板数据
DEFAULT_TEMPLATES = [
    {"name": "早起", "icon": "🌅", "color": "#FF9800", "frequency": "daily"},
    {"name": "喝水", "icon": "💧", "color": "#2196F3", "frequency": "daily"},
    {"name": "运动", "icon": "🏃", "color": "#4CAF50", "frequency": "weekday"},
    {"name": "阅读", "icon": "📚", "color": "#9C27B0", "frequency": "daily"},
    {"name": "早睡", "icon": "🌙", "color": "#673AB7", "frequency": "daily"},
    {"name": "冥想", "icon": "🧘", "color": "#00BCD4", "frequency": "weekly"},
    {"name": "学习", "icon": "📖", "color": "#E91E63", "frequency": "weekday"},
    {"name": "记账", "icon": "💰", "color": "#FFC107", "frequency": "daily"},
]


def init_default_templates(db: Session):
    """
    初始化默认习惯模板
    
    如果数据库中没有任何模板，则创建默认模板
    
    Args:
        db: 数据库会话
    """
    existing_count = db.query(HabitTemplate).count()
    if existing_count > 0:
        logger.info(f"数据库中已有 {existing_count} 个习惯模板，跳过初始化")
        return
    
    logger.info("开始初始化默认习惯模板...")
    
    for template_data in DEFAULT_TEMPLATES:
        template = HabitTemplate(
            name=template_data["name"],
            icon=template_data["icon"],
            color=template_data["color"],
            frequency=template_data["frequency"],
            is_active=True
        )
        db.add(template)
    
    db.commit()
    logger.info(f"成功创建 {len(DEFAULT_TEMPLATES)} 个默认习惯模板")


def init_admin_user(db: Session, username: str = "admin", password: str = "admin123"):
    """
    初始化默认管理员用户
    
    如果数据库中没有管理员用户，则创建一个默认管理员
    
    Args:
        db: 数据库会话
        username: 管理员用户名
        password: 管理员密码
    """
    existing_admin = db.query(User).filter(User.role == UserRole.ADMIN).first()
    if existing_admin:
        logger.info("数据库中已有管理员用户，跳过初始化")
        return
    
    logger.info("开始初始化默认管理员用户...")
    
    from app.services.user_service import UserService
    from app.schemas.schemas import UserCreate
    
    # 创建UserCreate对象
    user_data = UserCreate(
        phone="18888888888",
        password=password,
        nickname="管理员"
    )
    
    admin_user = UserService.create_user(db, user_data)
    
    # 更新角色为管理员
    admin_user.role = UserRole.ADMIN
    db.commit()
    db.refresh(admin_user)
    
    logger.info(f"成功创建默认管理员用户: user_id={admin_user.id}")


def init_default_data(db: Session):
    """
    初始化所有默认数据
    
    Args:
        db: 数据库会话
    """
    logger.info("开始初始化默认数据...")
    init_default_templates(db)
    init_admin_user(db)
    logger.info("默认数据初始化完成")


if __name__ == "__main__":
    # 直接运行时初始化数据
    logging.basicConfig(level=logging.INFO)
    db = next(get_db())
    init_default_data(db)

