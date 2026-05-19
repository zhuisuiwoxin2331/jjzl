"""
安全认证模块

该模块负责：
1. 密码加密与验证
2. JWT令牌的生成与解析
3. 访问令牌和刷新令牌的管理
4. 令牌黑名单管理

使用passlib进行密码哈希，jose库处理JWT令牌
"""

import logging
from datetime import datetime, timedelta
from typing import Optional, Set
from jose import JWTError, jwt
from passlib.context import CryptContext
from app.core.config import settings

logger = logging.getLogger(__name__)

pwd_context = CryptContext(schemes=["pbkdf2_sha256"], deprecated="auto")

token_blacklist: Set[str] = set()


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """验证密码是否正确"""
    logger.debug("验证密码")
    return pwd_context.verify(plain_password, hashed_password)


def get_password_hash(password: str) -> str:
    """对密码进行哈希处理"""
    logger.debug("生成密码哈希")
    return pwd_context.hash(password)


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    """创建访问令牌（Access Token）"""
    logger.debug("创建访问令牌")
    to_encode = data.copy()

    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)

    to_encode.update({"exp": expire, "type": "access"})

    encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
    logger.debug(f"访问令牌创建成功，过期时间: {expire}")

    return encoded_jwt


def create_refresh_token(data: dict) -> str:
    """创建刷新令牌（Refresh Token）"""
    logger.debug("创建刷新令牌")
    to_encode = data.copy()

    expire = datetime.utcnow() + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)

    to_encode.update({"exp": expire, "type": "refresh"})

    encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
    logger.debug(f"刷新令牌创建成功，过期时间: {expire}")

    return encoded_jwt


def add_to_blacklist(token: str) -> None:
    """将令牌加入黑名单"""
    logger.debug("将令牌加入黑名单")
    token_blacklist.add(token)


def is_token_blacklisted(token: str) -> bool:
    """检查令牌是否在黑名单中"""
    return token in token_blacklist


def decode_token(token: str) -> Optional[dict]:
    """解析JWT令牌"""
    logger.debug("解析JWT令牌")

    if is_token_blacklisted(token):
        logger.warning("令牌已在黑名单中")
        return None

    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        logger.debug("JWT令牌解析成功")
        return payload
    except JWTError as e:
        logger.warning(f"JWT令牌解析失败: {e}")
        return None
