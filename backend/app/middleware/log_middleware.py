"""
API日志中间件

自动记录所有API请求和响应日志，包括：
- 请求方法、URL、参数
- 响应状态码、处理时长
- 用户信息（如果已登录）
- IP地址、User-Agent

支持异步处理，不影响请求响应性能
"""

import logging
import time
import json
from datetime import datetime
from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware, RequestResponseEndpoint
from sqlalchemy.orm import Session

from app.core.database import SessionLocal
from app.models.logs import LogType, OperationCategory, LogLevel
from app.services.log_service import LogService

logger = logging.getLogger(__name__)


class APILogMiddleware(BaseHTTPMiddleware):
    """
    API请求日志中间件
    
    自动记录所有HTTP请求和响应信息到数据库
    """
    
    async def dispatch(self, request: Request, call_next: RequestResponseEndpoint) -> Response:
        """
        处理请求并记录日志
        
        Args:
            request: 请求对象
            call_next: 下一个处理函数
        
        Returns:
            Response: 响应对象
        """
        # 记录开始时间
        start_time = time.time()
        
        # 获取请求信息
        method = request.method
        url = str(request.url)
        path = request.url.path
        
        # 跳过健康检查和静态文件
        if path.startswith("/health") or path.startswith("/static"):
            return await call_next(request)
        
        # 获取客户端IP
        client_ip = self._get_client_ip(request)
        
        # 获取User-Agent
        user_agent = request.headers.get("user-agent", "")
        
        # 获取请求参数
        request_params = await self._get_request_params(request)
        
        # 从请求头获取用户信息（如果已登录）
        user_info = self._extract_user_info(request)
        
        # 记录请求日志
        db = SessionLocal()
        try:
            LogService.log_api_request(
                db=db,
                request_method=method,
                request_url=url,
                request_params=request_params,
                user_id=user_info.get("user_id"),
                user_phone=user_info.get("user_phone"),
                user_nickname=user_info.get("user_nickname"),
                ip_address=client_ip,
                user_agent=user_agent
            )
        except Exception as e:
            logger.error(f"记录请求日志失败: {e}")
        finally:
            db.close()
        
        # 执行实际请求
        response_data = None
        try:
            response = await call_next(request)
            
            # 捕获响应数据
            body = b""
            async for chunk in response.body_iterator:
                body += chunk
            
            # 尝试解析响应数据
            try:
                response_data = body.decode("utf-8")
                if response_data:
                    try:
                        response_data = json.loads(response_data)
                    except:
                        pass
            except:
                pass
            
            # 创建新的响应对象
            response = Response(
                content=body,
                status_code=response.status_code,
                headers=dict(response.headers),
                media_type=response.media_type
            )
        except Exception as e:
            # 记录异常日志
            duration = (time.time() - start_time) * 1000
            db = SessionLocal()
            try:
                LogService.log_error(
                    db=db,
                    log_type=LogType.API,
                    operation_category=OperationCategory.API_RESPONSE,
                    operation_content=f"请求处理异常: {str(e)}",
                    user_id=user_info.get("user_id"),
                    user_phone=user_info.get("user_phone"),
                    request_url=url,
                    ip_address=client_ip
                )
            except Exception as log_e:
                logger.error(f"记录异常日志失败: {log_e}")
            finally:
                db.close()
            
            raise
        
        # 记录响应日志
        duration = (time.time() - start_time) * 1000
        status_code = response.status_code
        
        db = SessionLocal()
        try:
            LogService.log_api_response(
                db=db,
                request_method=method,
                request_url=url,
                status_code=status_code,
                duration=round(duration, 2),
                response_data=response_data,
                user_id=user_info.get("user_id"),
                user_phone=user_info.get("user_phone"),
                user_nickname=user_info.get("user_nickname")
            )
        except Exception as e:
            logger.error(f"记录响应日志失败: {e}")
        finally:
            db.close()
        
        return response
    
    @staticmethod
    def _get_client_ip(request: Request) -> str:
        """
        获取客户端IP地址
        
        Args:
            request: 请求对象
        
        Returns:
            str: IP地址
        """
        # 优先从X-Forwarded-For获取（经过代理的情况）
        x_forwarded_for = request.headers.get("x-forwarded-for")
        if x_forwarded_for:
            return x_forwarded_for.split(",")[0].strip()
        
        # 从X-Real-IP获取
        x_real_ip = request.headers.get("x-real-ip")
        if x_real_ip:
            return x_real_ip
        
        # 直接获取客户端地址
        client = request.client
        if client:
            return client.host
        
        return "unknown"
    
    @staticmethod
    async def _get_request_params(request: Request) -> dict:
        """
        获取请求参数
        
        Args:
            request: 请求对象
        
        Returns:
            dict: 请求参数
        """
        params = {}
        
        # 获取URL查询参数
        if request.query_params:
            params["query"] = dict(request.query_params)
        
        # 获取请求体
        try:
            if request.method in ["POST", "PUT", "PATCH"]:
                try:
                    body = await request.json()
                    if body:
                        params["body"] = body
                except Exception:
                    # 如果不是JSON格式，尝试读取原始内容
                    try:
                        body = await request.body()
                        params["body"] = body.decode("utf-8")[:1000]  # 限制长度
                    except Exception:
                        pass
        except Exception as e:
            logger.debug(f"获取请求参数失败: {e}")
        
        return params if params else None
    
    @staticmethod
    def _extract_user_info(request: Request) -> dict:
        """
        从请求头中提取用户信息
        
        Args:
            request: 请求对象
        
        Returns:
            dict: 用户信息
        """
        user_info = {}
        
        # 尝试从请求头获取用户信息（由认证中间件设置）
        if hasattr(request.state, "user"):
            user = request.state.user
            user_info["user_id"] = user.get("id")
            user_info["user_phone"] = user.get("phone")
            user_info["user_nickname"] = user.get("nickname")
            return user_info
        
        # 如果没有通过认证中间件设置，尝试从JWT token中解析
        auth_header = request.headers.get("authorization")
        if auth_header and auth_header.startswith("Bearer "):
            from app.core.security import decode_token
            token = auth_header[7:]
            try:
                payload = decode_token(token)
                if payload and payload.get("type") == "access":
                    user_info["user_id"] = payload.get("sub")
                    user_info["user_phone"] = payload.get("phone")
                    user_info["user_nickname"] = payload.get("nickname")
            except Exception as e:
                logger.debug(f"解析JWT失败: {e}")
        
        return user_info
