"""
配置管理模块

该模块负责加载和管理应用程序的所有配置项，包括：
- 项目基本信息（名称、版本、API前缀）
- 数据库连接配置
- JWT认证相关配置

使用pydantic_settings进行配置管理，支持从环境变量和.env文件加载配置
"""

import os
from typing import List
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """
    应用配置类

    定义了应用程序运行所需的所有配置项，支持通过环境变量或.env文件覆盖默认值
    """

    PROJECT_NAME: str = "极简自律后端服务"
    VERSION: str = "1.0.0"
    API_V1_STR: str = "/api/v1"

    DATABASE_URL: str = os.getenv(
        "DATABASE_URL",
        "mysql+pymysql://root:root@192.168.100.159:3306/jjzl?charset=utf8mb4"
    )

    SECRET_KEY: str = os.getenv("SECRET_KEY", "change-this-in-production-32-chars")
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 120
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7

    ALLOWED_ORIGINS: List[str] = os.getenv(
        "ALLOWED_ORIGINS",
        "http://localhost:5173,http://localhost:3000"
    ).split(",")

    class Config:
        case_sensitive = True
        env_file = ".env"


settings = Settings()
