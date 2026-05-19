"""
字符编码中间件

确保所有API响应使用UTF-8编码，解决中文和Emoji乱码问题
"""

from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.types import Receive, Scope, Send, Message
import logging

logger = logging.getLogger(__name__)


class UTF8EncodingMiddleware(BaseHTTPMiddleware):
    """
    UTF-8编码中间件
    
    确保所有响应都使用UTF-8编码
    """
    
    async def dispatch(self, request: Request, call_next) -> Response:
        response = await call_next(request)
        
        if hasattr(response, 'headers'):
            if 'content-type' in response.headers:
                content_type = response.headers['content-type']
                if 'charset' not in content_type.lower():
                    if 'application/json' in content_type:
                        response.headers['content-type'] = 'application/json; charset=utf-8'
                    elif 'text/' in content_type:
                        response.headers['content-type'] = content_type + '; charset=utf-8'
            else:
                response.headers['content-type'] = 'application/json; charset=utf-8'
        
        return response
