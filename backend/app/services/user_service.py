"""
用户服务模块

该模块提供用户相关的业务逻辑，包括：
- 用户查询（按ID、手机号、微信OpenID）
- 用户创建（普通注册、微信登录）
- 用户信息更新
- 用户密码验证
- 用户统计（总用户数、今日活跃用户数）
- 预设习惯创建

所有方法均为静态方法，通过数据库会话进行操作
"""

import logging
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import Optional
from app.models.models import User, UserRole
from app.schemas.schemas import UserCreate, UserUpdate
from app.core.security import get_password_hash, verify_password

# 配置日志
logger = logging.getLogger(__name__)


class UserService:
    """
    用户服务类
    
    提供用户管理相关的所有业务逻辑方法
    """
    
    @staticmethod
    def get_user_by_id(db: Session, user_id: int) -> Optional[User]:
        """
        根据用户ID查询用户
        
        Args:
            db: 数据库会话
            user_id: 用户ID
        
        Returns:
            Optional[User]: 用户对象，如果不存在返回None
        """
        logger.debug(f"根据ID查询用户: user_id={user_id}")
        return db.query(User).filter(User.id == user_id).first()

    @staticmethod
    def get_user_by_phone(db: Session, phone: str) -> Optional[User]:
        """
        根据手机号查询用户
        
        Args:
            db: 数据库会话
            phone: 用户手机号
        
        Returns:
            Optional[User]: 用户对象，如果不存在返回None
        """
        logger.debug(f"根据手机号查询用户: phone={phone}")
        return db.query(User).filter(User.phone == phone).first()

    @staticmethod
    def get_user_by_wx_openid(db: Session, openid: str) -> Optional[User]:
        """
        根据微信OpenID查询用户
        
        Args:
            db: 数据库会话
            openid: 微信用户唯一标识
        
        Returns:
            Optional[User]: 用户对象，如果不存在返回None
        """
        logger.debug(f"根据微信OpenID查询用户: openid={openid[:10]}...")
        return db.query(User).filter(User.wx_openid == openid).first()

    @staticmethod
    def create_user(db: Session, user_data: UserCreate) -> User:
        """
        创建普通用户
        
        Args:
            db: 数据库会话
            user_data: 用户创建数据（手机号、密码、昵称）
        
        Returns:
            User: 创建的用户对象
        """
        logger.info(f"创建用户: phone={user_data.phone}")
        
        # 对密码进行哈希处理
        hashed_password = get_password_hash(user_data.password)
        
        # 创建用户对象
        db_user = User(
            phone=user_data.phone,
            nickname=user_data.nickname or f"用户{user_data.phone[-4:]}",
            password_hash=hashed_password,
            role=UserRole.USER
        )
        
        # 保存到数据库
        db.add(db_user)
        db.commit()
        db.refresh(db_user)
        
        logger.info(f"用户创建成功: user_id={db_user.id}")
        return db_user

    @staticmethod
    def create_wx_user(db: Session, openid: str, nickname: Optional[str] = None, avatar: Optional[str] = None) -> User:
        """
        创建微信用户
        
        Args:
            db: 数据库会话
            openid: 微信用户唯一标识
            nickname: 用户昵称（可选）
            avatar: 用户头像URL（可选）
        
        Returns:
            User: 创建的用户对象
        """
        logger.info(f"创建微信用户: openid={openid[:10]}...")
        
        db_user = User(
            wx_openid=openid,
            nickname=nickname or "微信用户",
            avatar=avatar,
            role=UserRole.USER
        )
        
        db.add(db_user)
        db.commit()
        db.refresh(db_user)
        
        logger.info(f"微信用户创建成功: user_id={db_user.id}")
        return db_user

    @staticmethod
    def update_user(db: Session, user_id: int, user_data: UserUpdate) -> Optional[User]:
        """
        更新用户信息
        
        Args:
            db: 数据库会话
            user_id: 用户ID
            user_data: 用户更新数据
        
        Returns:
            Optional[User]: 更新后的用户对象，如果不存在返回None
        """
        logger.info(f"更新用户信息: user_id={user_id}")
        
        db_user = db.query(User).filter(User.id == user_id).first()
        if not db_user:
            logger.warning(f"用户不存在: user_id={user_id}")
            return None
        
        # 获取更新数据（排除未设置的字段）
        update_data = user_data.model_dump(exclude_unset=True)
        for key, value in update_data.items():
            setattr(db_user, key, value)
        
        db.commit()
        db.refresh(db_user)
        
        logger.info(f"用户信息更新成功: user_id={user_id}")
        return db_user

    @staticmethod
    def verify_user_password(db: Session, phone: str, password: str) -> Optional[User]:
        """
        验证用户密码
        
        Args:
            db: 数据库会话
            phone: 用户手机号
            password: 用户输入的密码
        
        Returns:
            Optional[User]: 用户对象，如果验证失败返回None
        """
        logger.debug(f"验证用户密码: phone={phone}")
        
        db_user = UserService.get_user_by_phone(db, phone)
        if not db_user or not db_user.password_hash:
            logger.warning(f"用户不存在或未设置密码: phone={phone}")
            return None
        
        if not verify_password(password, db_user.password_hash):
            logger.warning(f"密码验证失败: phone={phone}")
            return None
        
        return db_user

    @staticmethod
    def get_all_users(db: Session, skip: int = 0, limit: int = 100):
        """
        获取所有用户列表（管理员专用）
        
        Args:
            db: 数据库会话
            skip: 跳过数量
            limit: 返回数量限制
        
        Returns:
            List[User]: 用户列表
        """
        logger.debug(f"获取所有用户: skip={skip}, limit={limit}")
        return db.query(User).offset(skip).limit(limit).all()

    @staticmethod
    def count_users(db: Session) -> int:
        """
        获取用户总数
        
        Args:
            db: 数据库会话
        
        Returns:
            int: 用户总数
        """
        logger.debug("统计用户总数")
        return db.query(func.count(User.id)).scalar()

    @staticmethod
    def count_today_active_users(db: Session) -> int:
        """
        获取今日活跃用户数（有打卡记录的用户）
        
        Args:
            db: 数据库会话
        
        Returns:
            int: 今日活跃用户数
        """
        logger.debug("统计今日活跃用户")
        
        from app.models.models import Checkin
        from datetime import date
        
        today = date.today().isoformat()
        return db.query(func.count(func.distinct(Checkin.user_id))).filter(
            Checkin.checkin_date == today
        ).scalar()

    @staticmethod
    def create_preset_habits(db: Session, user_id: int):
        """
        为新用户创建预设习惯
        
        Args:
            db: 数据库会话
            user_id: 用户ID
        """
        from app.models.models import Habit
        logger.info(f"为用户创建预设习惯: user_id={user_id}")
        
        # 预设习惯列表
        preset_habits = [
            Habit(
                user_id=user_id,
                name="早起",
                icon="🌅",
                color="#FF9800",
                frequency="daily",
                is_preset=True
            ),
            Habit(
                user_id=user_id,
                name="阅读",
                icon="📚",
                color="#9C27B0",
                frequency="daily",
                is_preset=True
            ),
            Habit(
                user_id=user_id,
                name="运动",
                icon="🏃",
                color="#4CAF50",
                frequency="daily",
                is_preset=True
            ),
            Habit(
                user_id=user_id,
                name="喝水",
                icon="💧",
                color="#2196F3",
                frequency="daily",
                is_preset=True
            ),
            Habit(
                user_id=user_id,
                name="早睡",
                icon="🌙",
                color="#673AB7",
                frequency="daily",
                is_preset=True
            )
        ]
        
        for habit in preset_habits:
            db.add(habit)
        
        db.commit()
        logger.info(f"预设习惯创建完成: user_id={user_id}, count={len(preset_habits)}")
