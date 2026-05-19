"""
数据库连接管理模块

该模块负责：
1. 创建SQLAlchemy引擎
2. 创建数据库会话工厂
3. 定义ORM基类
4. 提供数据库会话依赖注入函数

使用SQLAlchemy ORM进行数据库操作，支持连接池配置
"""

import logging
from sqlalchemy import create_engine, text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from app.core.config import settings

# 配置日志
logger = logging.getLogger(__name__)

# 创建数据库引擎
# pool_pre_ping: 连接池连接前检查连接是否有效
# pool_recycle: 连接回收时间（秒），防止数据库连接超时
logger.info(f"创建数据库引擎: {settings.DATABASE_URL}")
engine = create_engine(
    settings.DATABASE_URL,
    pool_pre_ping=True,
    pool_recycle=3600,
    connect_args={"charset": "utf8mb4"} if "mysql" in settings.DATABASE_URL else {}
)

# 创建会话工厂
# autocommit=False: 关闭自动提交
# autoflush=False: 关闭自动刷新
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# 定义ORM基类
# 所有数据库模型都需要继承此类
Base = declarative_base()


def init_database_charset():
    """
    初始化数据库字符集
    
    确保数据库使用utf8mb4字符集，支持中文和Emoji
    """
    try:
        with engine.connect() as conn:
            conn.execute(text("SET NAMES utf8mb4"))
            conn.commit()
            logger.info("数据库字符集初始化完成: utf8mb4")
    except Exception as e:
        logger.warning(f"数据库字符集初始化警告: {str(e)}")


def get_db():
    """
    数据库会话依赖注入函数
    
    该函数用于FastAPI的依赖注入，为每个请求提供一个数据库会话
    使用yield实现上下文管理，确保会话在请求结束后自动关闭
    
    Returns:
        Session: SQLAlchemy数据库会话对象
    """
    logger.debug("创建数据库会话")
    db = SessionLocal()
    try:
        db.execute(text("SET time_zone = '+08:00'"))
        db.execute(text("SET NAMES utf8mb4"))
        db.commit()
        yield db
    finally:
        logger.debug("关闭数据库会话")
        db.close()
