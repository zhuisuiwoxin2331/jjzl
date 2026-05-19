"""
日记API测试
"""

import pytest


class TestDiaryCreate:
    """创建日记测试"""
    
    def test_create_diary_success(self, client, auth_headers):
        """测试创建日记成功"""
        response = client.post("/api/v1/diaries", json={
            "content": "今天心情很好",
            "mood": "happy",
            "diary_date": "2026-05-19"
        }, headers=auth_headers)
        assert response.status_code == 200
        data = response.json()
        assert data["content"] == "今天心情很好"
        assert data["mood"] == "happy"
    
    def test_create_diary_with_sad_mood(self, client, auth_headers):
        """测试创建悲伤心情日记"""
        response = client.post("/api/v1/diaries", json={
            "content": "今天有点累",
            "mood": "sad",
            "diary_date": "2026-05-18"
        }, headers=auth_headers)
        assert response.status_code == 200
        assert response.json()["mood"] == "sad"
    
    def test_create_diary_without_auth(self, client):
        """测试无认证创建日记"""
        response = client.post("/api/v1/diaries", json={
            "content": "测试日记",
            "mood": "neutral",
            "diary_date": "2026-05-19"
        })
        assert response.status_code == 401


class TestDiaryList:
    """获取日记列表测试"""
    
    def test_get_diaries_success(self, client, auth_headers):
        """测试获取日记列表成功"""
        response = client.get("/api/v1/diaries", headers=auth_headers)
        assert response.status_code == 200
    
    def test_get_diaries_by_date(self, client, auth_headers):
        """测试按日期获取日记"""
        client.post("/api/v1/diaries", json={
            "content": "今日日记",
            "mood": "happy",
            "diary_date": "2026-05-19"
        }, headers=auth_headers)
        
        response = client.get("/api/v1/diaries?diary_date=2026-05-19", headers=auth_headers)
        assert response.status_code == 200


class TestDiaryUpdate:
    """更新日记测试"""
    
    def test_update_diary_success(self, client, auth_headers):
        """测试更新日记成功"""
        create_response = client.post("/api/v1/diaries", json={
            "content": "原始内容",
            "mood": "neutral",
            "diary_date": "2026-05-19"
        }, headers=auth_headers)
        diary_id = create_response.json()["id"]
        
        response = client.put(f"/api/v1/diaries/{diary_id}", json={
            "content": "更新后的内容",
            "mood": "happy"
        }, headers=auth_headers)
        assert response.status_code == 200
        assert response.json()["content"] == "更新后的内容"


class TestDiaryDelete:
    """删除日记测试"""
    
    def test_delete_diary_success(self, client, auth_headers):
        """测试删除日记成功"""
        create_response = client.post("/api/v1/diaries", json={
            "content": "待删除的日记",
            "mood": "neutral",
            "diary_date": "2026-05-19"
        }, headers=auth_headers)
        diary_id = create_response.json()["id"]
        
        response = client.delete(f"/api/v1/diaries/{diary_id}", headers=auth_headers)
        assert response.status_code == 200
