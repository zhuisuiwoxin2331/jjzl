"""
请求频率限制中间件

实现API请求频率限制，防止暴力攻击：
- 基于IP地址的限制
- 基于用户的限制
- 可配置的限流策略
"""

import logging
import time
from collections import defaultdict
from datetime import datetime, timedelta
from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware, RequestResponseEndpoint

logger = logging.getLogger(__name__)


class RateLimitMiddleware(BaseHTTPMiddleware):
    def __init__(self, app, requests_per_minute: int = 60, requests_per_hour: int = 1000):
        super().__init__(app)
        self.requests_per_minute = requests_per_minute
        self.requests_per_hour = requests_per_hour
        self.ip_requests = defaultdict(list)
        self.user_requests = defaultdict(list)

    async def dispatch(self, request: Request, call_next: RequestResponseEndpoint) -> Response:
        client_ip = self._get_client_ip(request)
        path = request.url.path

        if path.startswith("/health") or path.startswith("/docs") or path.startswith("/openapi"):
            return await call_next(request)

        now = datetime.now()
        minute_ago = now - timedelta(minutes=1)
        hour_ago = now - timedelta(hours=1)

        recent_ip_requests = [t for t in self.ip_requests[client_ip] if t > minute_ago]
        hourly_ip_requests = [t for t in self.ip_requests[client_ip] if t > hour_ago]

        if len(recent_ip_requests) >= self.requests_per_minute:
            logger.warning(f"Rate limit exceeded for IP {client_ip}: {len(recent_ip_requests)} requests in last minute")
            return Response(
                content='{"detail":"请求过于频繁，请稍后再试"}',
                status_code=429,
                media_type="application/json"
            )

        if len(hourly_ip_requests) >= self.requests_per_hour:
            logger.warning(f"Hourly rate limit exceeded for IP {client_ip}: {len(hourly_ip_requests)} requests in last hour")
            return Response(
                content='{"detail":"请求过于频繁，请稍后再试"}',
                status_code=429,
                media_type="application/json"
            )

        self.ip_requests[client_ip] = recent_ip_requests + [now]

        user_id = self._get_user_id(request)
        if user_id:
            recent_user_requests = [t for t in self.user_requests[user_id] if t > minute_ago]
            hourly_user_requests = [t for t in self.user_requests[user_id] if t > hour_ago]

            if len(recent_user_requests) >= self.requests_per_minute:
                return Response(
                    content='{"detail":"请求过于频繁，请稍后再试"}',
                    status_code=429,
                    media_type="application/json"
                )

            if len(hourly_user_requests) >= self.requests_per_hour:
                return Response(
                    content='{"detail":"请求过于频繁，请稍后再试"}',
                    status_code=429,
                    media_type="application/json"
                )

            self.user_requests[user_id] = recent_user_requests + [now]

        return await call_next(request)

    @staticmethod
    def _get_client_ip(request: Request) -> str:
        x_forwarded_for = request.headers.get("x-forwarded-for")
        if x_forwarded_for:
            return x_forwarded_for.split(",")[0].strip()
        x_real_ip = request.headers.get("x-real-ip")
        if x_real_ip:
            return x_real_ip
        client = request.client
        if client:
            return client.host
        return "unknown"

    @staticmethod
    def _get_user_id(request: Request) -> str:
        auth_header = request.headers.get("authorization")
        if auth_header and auth_header.startswith("Bearer "):
            try:
                from app.core.security import decode_token
                token = auth_header[7:]
                payload = decode_token(token)
                if payload:
                    return payload.get("sub")
            except Exception as e:
                logger.debug(f"解析用户ID失败: {str(e)}")
                pass
        return None