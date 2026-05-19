"""
用户认证API测试
"""

import pytest
from fastapi.testclient import TestClient


class TestAuthRegister:
    """用户注册测试"""
    
    def test_register_success(self, client):
        """测试注册成功"""
        response = client.post("/api/v1/auth/register", json={
            "phone": "13900000001",
            "password": "Test123456",
            "nickname": "新用户"
        })
        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
        assert "refresh_token" in data
        assert data["user"]["phone"] == "13900000001"
    
    def test_register_duplicate_phone(self, client):
        """测试重复手机号注册"""
        user_data = {
            "phone": "13900000002",
            "password": "Test123456",
            "nickname": "用户1"
        }
        client.post("/api/v1/auth/register", json=user_data)
        
        response = client.post("/api/v1/auth/register", json=user_data)
        assert response.status_code == 400
    
    def test_register_invalid_phone(self, client):
        """测试无效手机号"""
        response = client.post("/api/v1/auth/register", json={
            "phone": "invalid",
            "password": "Test123456",
            "nickname": "用户"
        })
        assert response.status_code == 422


class TestAuthLogin:
    """用户登录测试"""
    
    def test_login_success(self, client, test_user_data):
        """测试登录成功"""
        client.post("/api/v1/auth/register", json=test_user_data)
        
        response = client.post("/api/v1/auth/login", json={
            "phone": test_user_data["phone"],
            "password": test_user_data["password"]
        })
        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
        assert "refresh_token" in data
    
    def test_login_wrong_password(self, client, test_user_data):
        """测试错误密码登录"""
        client.post("/api/v1/auth/register", json=test_user_data)
        
        response = client.post("/api/v1/auth/login", json={
            "phone": test_user_data["phone"],
            "password": "WrongPassword"
        })
        assert response.status_code == 401
    
    def test_login_nonexistent_user(self, client):
        """测试不存在用户登录"""
        response = client.post("/api/v1/auth/login", json={
            "phone": "19999999999",
            "password": "Test123456"
        })
        assert response.status_code == 401


class TestAuthLogout:
    """用户登出测试"""
    
    def test_logout_success(self, client, auth_headers):
        """测试登出成功"""
        response = client.post("/api/v1/auth/logout", headers=auth_headers)
        assert response.status_code == 200
    
    def test_logout_invalid_token(self, client):
        """测试无效令牌登出"""
        response = client.post("/api/v1/auth/logout", headers={
            "Authorization": "Bearer invalid_token"
        })
        assert response.status_code == 401


class TestTokenRefresh:
    """令牌刷新测试"""
    
    def test_refresh_success(self, client, test_user_data):
        """测试刷新令牌成功"""
        register_response = client.post("/api/v1/auth/register", json=test_user_data)
        refresh_token = register_response.json()["refresh_token"]
        
        response = client.post("/api/v1/auth/refresh", json={
            "refresh_token": refresh_token
        })
        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
        assert "refresh_token" in data
    
    def test_refresh_invalid_token(self, client):
        """测试无效刷新令牌"""
        response = client.post("/api/v1/auth/refresh", json={
            "refresh_token": "invalid_token"
        })
        assert response.status_code == 401
