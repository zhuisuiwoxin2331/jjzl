"""
极简自律后端服务 - FastAPI主入口文件

该文件是后端服务的启动入口，负责：
1. 初始化FastAPI应用实例
2. 配置CORS跨域中间件
3. 注册所有路由模块
4. 提供健康检查接口
5. 配置日志中间件

技术栈：FastAPI + SQLAlchemy + SQLite
"""

import logging
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.core.database import engine, Base, init_database_charset

# 导入路由模块
from app.routes import auth, habits, todos, diaries, statistics, admin, logs

# 导入日志中间件
from app.middleware.log_middleware import APILogMiddleware
from app.middleware.rate_limit_middleware import RateLimitMiddleware
from app.middleware.encoding_middleware import UTF8EncodingMiddleware

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

# 创建数据库表（如果不存在）
logger.info("正在初始化数据库表...")
init_database_charset()
Base.metadata.create_all(bind=engine)
logger.info("数据库表初始化完成")

# 初始化默认数据
logger.info("正在初始化默认数据...")
from app.initial_data import init_default_data
from app.core.database import get_db
try:
    db = next(get_db())
    init_default_data(db)
    logger.info("默认数据初始化完成")
except Exception as e:
    logger.error(f"初始化默认数据失败: {str(e)}")

# 创建FastAPI应用实例
app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
    openapi_url=f"{settings.API_V1_STR}/openapi.json",
    docs_url="/docs",
    redoc_url="/redoc"
)

# 配置CORS跨域中间件
logger.info("配置CORS跨域中间件...")
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE"],
    allow_headers=["*"],
)

logger.info("配置UTF-8编码中间件...")
app.add_middleware(UTF8EncodingMiddleware)

# 添加请求频率限制中间件（暂时注释以排查问题）
# logger.info("配置请求频率限制中间件...")
# app.add_middleware(RateLimitMiddleware, requests_per_minute=60, requests_per_hour=1000)

logger.info("配置API日志中间件...")
app.add_middleware(APILogMiddleware)

# 注册路由
logger.info("注册API路由...")
app.include_router(auth.router, prefix=settings.API_V1_STR)
app.include_router(habits.router, prefix=settings.API_V1_STR)
app.include_router(todos.router, prefix=settings.API_V1_STR)
app.include_router(diaries.router, prefix=settings.API_V1_STR)
app.include_router(statistics.router, prefix=settings.API_V1_STR)
app.include_router(admin.router, prefix=settings.API_V1_STR)
app.include_router(logs.router, prefix=f"{settings.API_V1_STR}/logs")
logger.info("路由注册完成")


@app.get("/")
def root():
    """
    服务根路径接口
    返回服务名称和版本信息
    """
    logger.debug("访问服务根路径")
    return {"message": "极简自律后端服务", "version": settings.VERSION}


@app.get("/health")
def health_check():
    """
    健康检查接口
    用于监控服务运行状态
    """
    logger.debug("执行健康检查")
    return {"status": "healthy"}
