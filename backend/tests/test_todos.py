"""
待办清单API测试
"""

import pytest


class TestTodoCreate:
    """创建待办测试"""
    
    def test_create_todo_success(self, client, auth_headers):
        """测试创建待办成功"""
        response = client.post("/api/v1/todos", json={
            "title": "完成项目报告",
            "priority": "high"
        }, headers=auth_headers)
        assert response.status_code == 200
        data = response.json()
        assert data["title"] == "完成项目报告"
        assert data["is_completed"] == False
    
    def test_create_todo_with_description(self, client, auth_headers):
        """测试创建带描述的待办"""
        response = client.post("/api/v1/todos", json={
            "title": "学习新技术",
            "description": "学习FastAPI框架",
            "priority": "medium"
        }, headers=auth_headers)
        assert response.status_code == 200
        assert response.json()["description"] == "学习FastAPI框架"
    
    def test_create_todo_without_auth(self, client):
        """测试无认证创建待办"""
        response = client.post("/api/v1/todos", json={
            "title": "测试待办"
        })
        assert response.status_code == 401


class TestTodoList:
    """获取待办列表测试"""
    
    def test_get_todos_success(self, client, auth_headers):
        """测试获取待办列表成功"""
        response = client.get("/api/v1/todos", headers=auth_headers)
        assert response.status_code == 200
        assert isinstance(response.json(), list)
    
    def test_get_todos_exclude_completed(self, client, auth_headers):
        """测试获取未完成待办"""
        client.post("/api/v1/todos", json={
            "title": "待办1"
        }, headers=auth_headers)
        
        response = client.get("/api/v1/todos?include_completed=false", headers=auth_headers)
        assert response.status_code == 200


class TestTodoComplete:
    """完成待办测试"""
    
    def test_complete_todo_success(self, client, auth_headers):
        """测试完成待办成功"""
        create_response = client.post("/api/v1/todos", json={
            "title": "待完成的任务"
        }, headers=auth_headers)
        todo_id = create_response.json()["id"]
        
        response = client.post(f"/api/v1/todos/{todo_id}/complete", headers=auth_headers)
        assert response.status_code == 200
        data = response.json()
        assert data["is_completed"] == True
        assert data["completed_at"] is not None


class TestTodoUpdate:
    """更新待办测试"""
    
    def test_update_todo_success(self, client, auth_headers):
        """测试更新待办成功"""
        create_response = client.post("/api/v1/todos", json={
            "title": "原始标题"
        }, headers=auth_headers)
        todo_id = create_response.json()["id"]
        
        response = client.put(f"/api/v1/todos/{todo_id}", json={
            "title": "更新后的标题",
            "priority": "high"
        }, headers=auth_headers)
        assert response.status_code == 200
        assert response.json()["title"] == "更新后的标题"


class TestTodoDelete:
    """删除待办测试"""
    
    def test_delete_todo_success(self, client, auth_headers):
        """测试删除待办成功"""
        create_response = client.post("/api/v1/todos", json={
            "title": "待删除的待办"
        }, headers=auth_headers)
        todo_id = create_response.json()["id"]
        
        response = client.delete(f"/api/v1/todos/{todo_id}", headers=auth_headers)
        assert response.status_code == 200
