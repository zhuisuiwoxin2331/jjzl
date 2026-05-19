"""
习惯管理API测试
"""

import pytest


class TestHabitCreate:
    """创建习惯测试"""
    
    def test_create_habit_success(self, client, auth_headers):
        """测试创建习惯成功"""
        response = client.post("/api/v1/habits", json={
            "name": "阅读",
            "icon": "📚",
            "color": "#9C27B0",
            "frequency": "daily",
            "target_times": 1
        }, headers=auth_headers)
        assert response.status_code == 200
        data = response.json()
        assert data["name"] == "阅读"
        assert data["frequency"] == "daily"
    
    def test_create_habit_without_auth(self, client):
        """测试无认证创建习惯"""
        response = client.post("/api/v1/habits", json={
            "name": "运动",
            "frequency": "daily"
        })
        assert response.status_code == 401
    
    def test_create_habit_with_weekly_frequency(self, client, auth_headers):
        """测试创建周习惯"""
        response = client.post("/api/v1/habits", json={
            "name": "周报",
            "icon": "📝",
            "color": "#4CAF50",
            "frequency": "weekly",
            "target_times": 1
        }, headers=auth_headers)
        assert response.status_code == 200
        assert response.json()["frequency"] == "weekly"


class TestHabitList:
    """获取习惯列表测试"""
    
    def test_get_habits_success(self, client, auth_headers):
        """测试获取习惯列表成功"""
        response = client.get("/api/v1/habits", headers=auth_headers)
        assert response.status_code == 200
        assert isinstance(response.json(), list)
    
    def test_get_habits_without_auth(self, client):
        """测试无认证获取习惯列表"""
        response = client.get("/api/v1/habits")
        assert response.status_code == 401


class TestHabitUpdate:
    """更新习惯测试"""
    
    def test_update_habit_success(self, client, auth_headers):
        """测试更新习惯成功"""
        create_response = client.post("/api/v1/habits", json={
            "name": "早起",
            "frequency": "daily"
        }, headers=auth_headers)
        habit_id = create_response.json()["id"]
        
        response = client.put(f"/api/v1/habits/{habit_id}", json={
            "name": "早起打卡",
            "color": "#FF9800"
        }, headers=auth_headers)
        assert response.status_code == 200
        assert response.json()["name"] == "早起打卡"


class TestHabitDelete:
    """删除习惯测试"""
    
    def test_delete_habit_success(self, client, auth_headers):
        """测试删除习惯成功"""
        create_response = client.post("/api/v1/habits", json={
            "name": "临时习惯",
            "frequency": "daily"
        }, headers=auth_headers)
        habit_id = create_response.json()["id"]
        
        response = client.delete(f"/api/v1/habits/{habit_id}", headers=auth_headers)
        assert response.status_code == 200


class TestHabitCheckin:
    """打卡测试"""
    
    def test_checkin_success(self, client, auth_headers):
        """测试打卡成功"""
        create_response = client.post("/api/v1/habits", json={
            "name": "运动",
            "frequency": "daily"
        }, headers=auth_headers)
        habit_id = create_response.json()["id"]
        
        response = client.post("/api/v1/habits/checkin", json={
            "habit_id": habit_id,
            "checkin_date": "2026-05-19"
        }, headers=auth_headers)
        assert response.status_code == 200
        data = response.json()
        assert data["habit_id"] == habit_id
        assert data["is_duplicate"] == False
    
    def test_duplicate_checkin(self, client, auth_headers):
        """测试重复打卡"""
        create_response = client.post("/api/v1/habits", json={
            "name": "阅读",
            "frequency": "daily"
        }, headers=auth_headers)
        habit_id = create_response.json()["id"]
        
        client.post("/api/v1/habits/checkin", json={
            "habit_id": habit_id,
            "checkin_date": "2026-05-19"
        }, headers=auth_headers)
        
        response = client.post("/api/v1/habits/checkin", json={
            "habit_id": habit_id,
            "checkin_date": "2026-05-19"
        }, headers=auth_headers)
        assert response.status_code == 200
        assert response.json()["is_duplicate"] == True


class TestHabitStreak:
    """连续打卡测试"""
    
    def test_get_streak_success(self, client, auth_headers):
        """测试获取连续打卡天数"""
        create_response = client.post("/api/v1/habits", json={
            "name": "冥想",
            "frequency": "daily"
        }, headers=auth_headers)
        habit_id = create_response.json()["id"]
        
        response = client.get(f"/api/v1/habits/{habit_id}/streak", headers=auth_headers)
        assert response.status_code == 200
        data = response.json()
        assert "current_streak" in data
        assert "longest_streak" in data
