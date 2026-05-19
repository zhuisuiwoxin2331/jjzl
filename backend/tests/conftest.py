"""
Pytest配置文件

提供测试fixtures和配置
"""

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from fastapi.testclient import TestClient

from app.core.database import Base
from app.main import app
from app.core.config import settings


TEST_DATABASE_URL = "sqlite:///./test.db"


@pytest.fixture(scope="function")
def test_db():
    """
    测试数据库fixture
    
    每个测试函数使用独立的数据库会话
    """
    engine = create_engine(TEST_DATABASE_URL, connect_args={"check_same_thread": False})
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    
    Base.metadata.create_all(bind=engine)
    
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
        Base.metadata.drop_all(bind=engine)


@pytest.fixture(scope="function")
def client():
    """
    测试客户端fixture
    """
    return TestClient(app)


@pytest.fixture
def test_user_data():
    """
    测试用户数据
    """
    return {
        "phone": "13800138000",
        "password": "Test123456",
        "nickname": "测试用户"
    }


@pytest.fixture
def auth_headers(client, test_user_data):
    """
    认证头fixture
    
    注册并登录测试用户，返回认证头
    """
    client.post("/api/v1/auth/register", json=test_user_data)
    
    response = client.post("/api/v1/auth/login", json={
        "phone": test_user_data["phone"],
        "password": test_user_data["password"]
    })
    
    token = response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}
