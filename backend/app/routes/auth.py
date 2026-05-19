"""
认证路由模块

该模块提供用户认证相关的API接口，包括：
- 用户注册
- 用户登录
- 微信小程序登录
- 令牌刷新
- 获取/更新用户信息

所有接口均需要用户登录（除注册和登录接口外）
"""

import logging
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.security import decode_token, create_access_token, create_refresh_token, add_to_blacklist
from app.schemas.schemas import (
    UserCreate, UserLogin, UserResponse, TokenResponse,
    RefreshTokenRequest, UserUpdate
)
from app.services.user_service import UserService
from typing import Optional

# 配置日志
logger = logging.getLogger(__name__)

# 创建路由实例
router = APIRouter(prefix="/auth", tags=["认证"])

# 创建HTTPBearer实例用于获取Authorization头
security = HTTPBearer(auto_error=False)


def get_current_user(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(security),
    db: Session = Depends(get_db)
) -> Optional[dict]:
    """
    获取当前用户（依赖注入函数）
    
    从请求头中提取JWT令牌，解析并获取用户信息
    
    Args:
        credentials: HTTPAuthorizationCredentials对象，包含令牌
        db: 数据库会话
    
    Returns:
        Optional[dict]: 当前用户对象，如果未登录返回None
    """
    logger.debug("获取当前用户")
    
    # 如果没有提供认证凭据，返回None
    if not credentials:
        logger.debug("未提供认证凭据")
        return None
    
    # 提取令牌
    token = credentials.credentials
    logger.debug(f"提取到令牌: {token[:20]}...")
    
    # 解析令牌
    payload = decode_token(token)
    if not payload or payload.get("type") != "access":
        logger.warning("无效的访问令牌")
        return None
    
    # 获取用户ID
    user_id = payload.get("sub")
    if not user_id:
        logger.warning("令牌中未包含用户ID")
        return None
    
    # 根据用户ID查询用户
    user = UserService.get_user_by_id(db, int(user_id))
    logger.debug(f"查询到用户: {user.nickname if user else None}")
    
    return user


def get_current_active_user(
    user = Depends(get_current_user)
) -> dict:
    """
    获取当前活跃用户（依赖注入函数）
    
    确保用户已登录且处于活跃状态
    
    Args:
        user: 通过get_current_user获取的用户对象
    
    Returns:
        dict: 当前活跃用户对象
    
    Raises:
        HTTPException: 用户未登录或已被禁用时抛出
    """
    logger.debug("验证当前活跃用户")
    
    if not user:
        logger.warning("用户未登录")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="未登录"
        )
    
    if not user.is_active:
        logger.warning(f"用户已被禁用: {user.phone}")
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="用户已被禁用"
        )
    
    return user


@router.post("/register", response_model=TokenResponse)
def register(user_data: UserCreate, db: Session = Depends(get_db)):
    """
    用户注册接口
    
    创建新用户账户，并自动创建预设习惯
    
    Args:
        user_data: 用户注册数据（手机号、密码、昵称）
        db: 数据库会话
    
    Returns:
        TokenResponse: 包含访问令牌、刷新令牌和用户信息
    
    Raises:
        HTTPException: 手机号已注册时抛出
    """
    logger.info(f"用户注册请求: {user_data.phone}")
    
    # 检查手机号是否已注册
    existing_user = UserService.get_user_by_phone(db, user_data.phone)
    if existing_user:
        logger.warning(f"手机号已注册: {user_data.phone}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="手机号已注册"
        )
    
    # 创建用户
    user = UserService.create_user(db, user_data)
    logger.info(f"用户创建成功: {user.id}")
    
    # 创建预设习惯
    UserService.create_preset_habits(db, user.id)
    logger.debug(f"为用户 {user.id} 创建预设习惯")
    
    # 生成令牌（包含用户信息用于日志记录）
    access_token = create_access_token(data={
        "sub": str(user.id),
        "phone": user.phone,
        "nickname": user.nickname
    })
    refresh_token = create_refresh_token(data={"sub": str(user.id)})
    
    return TokenResponse(
        access_token=access_token,
        refresh_token=refresh_token,
        user=UserResponse.model_validate(user)
    )


@router.post("/login", response_model=TokenResponse)
def login(login_data: UserLogin, db: Session = Depends(get_db)):
    """
    用户登录接口
    
    验证用户手机号和密码，返回访问令牌和刷新令牌
    
    Args:
        login_data: 用户登录数据（手机号、密码）
        db: 数据库会话
    
    Returns:
        TokenResponse: 包含访问令牌、刷新令牌和用户信息
    
    Raises:
        HTTPException: 手机号或密码错误、用户已禁用时抛出
    """
    logger.info(f"用户登录请求: {login_data.phone}")
    
    # 验证用户密码
    user = UserService.verify_user_password(db, login_data.phone, login_data.password)
    if not user:
        logger.warning(f"登录失败: 手机号或密码错误 - {login_data.phone}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="手机号或密码错误"
        )
    
    # 检查用户是否活跃
    if not user.is_active:
        logger.warning(f"登录失败: 用户已被禁用 - {login_data.phone}")
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="用户已被禁用"
        )
    
    # 生成令牌（包含用户信息用于日志记录）
    access_token = create_access_token(data={
        "sub": str(user.id),
        "phone": user.phone,
        "nickname": user.nickname
    })
    refresh_token = create_refresh_token(data={"sub": str(user.id)})
    
    logger.info(f"用户登录成功: {user.id}")
    
    return TokenResponse(
        access_token=access_token,
        refresh_token=refresh_token,
        user=UserResponse.model_validate(user)
    )


@router.post("/wx-login", response_model=TokenResponse)
def wx_login(openid: str, nickname: Optional[str] = None, avatar: Optional[str] = None, db: Session = Depends(get_db)):
    """
    微信小程序登录接口
    
    通过微信OpenID进行登录，如果用户不存在则自动创建
    
    Args:
        openid: 微信用户唯一标识
        nickname: 用户昵称（可选）
        avatar: 用户头像URL（可选）
        db: 数据库会话
    
    Returns:
        TokenResponse: 包含访问令牌、刷新令牌和用户信息
    """
    logger.info(f"微信登录请求: {openid}")
    
    # 查询是否存在该微信用户
    user = UserService.get_user_by_wx_openid(db, openid)
    
    # 如果用户不存在，创建新用户
    if not user:
        logger.info(f"微信用户不存在，创建新用户: {openid}")
        user = UserService.create_wx_user(db, openid, nickname, avatar)
        # 创建预设习惯
        UserService.create_preset_habits(db, user.id)
    
    # 生成令牌（包含用户信息用于日志记录）
    access_token = create_access_token(data={
        "sub": str(user.id),
        "phone": user.phone,
        "nickname": user.nickname
    })
    refresh_token = create_refresh_token(data={"sub": str(user.id)})
    
    logger.info(f"微信登录成功: {user.id}")
    
    return TokenResponse(
        access_token=access_token,
        refresh_token=refresh_token,
        user=UserResponse.model_validate(user)
    )


@router.post("/refresh", response_model=TokenResponse)
def refresh_token(request: RefreshTokenRequest, db: Session = Depends(get_db)):
    """
    刷新访问令牌接口
    
    使用刷新令牌获取新的访问令牌和刷新令牌
    
    Args:
        request: 包含刷新令牌的请求体
        db: 数据库会话
    
    Returns:
        TokenResponse: 包含新的访问令牌、刷新令牌和用户信息
    
    Raises:
        HTTPException: 刷新令牌无效或用户不存在时抛出
    """
    logger.info("刷新令牌请求")
    
    # 解析刷新令牌
    payload = decode_token(request.refresh_token)
    if not payload or payload.get("type") != "refresh":
        logger.warning("无效的刷新令牌")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="无效的刷新令牌"
        )
    
    # 获取用户ID
    user_id = payload.get("sub")
    if not user_id:
        logger.warning("刷新令牌中未包含用户ID")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="无效的刷新令牌"
        )
    
    # 查询用户
    user = UserService.get_user_by_id(db, int(user_id))
    if not user or not user.is_active:
        logger.warning(f"用户不存在或已禁用: {user_id}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="用户不存在或已禁用"
        )
    
    # 生成新令牌
    access_token = create_access_token(data={"sub": str(user.id)})
    new_refresh_token = create_refresh_token(data={"sub": str(user.id)})
    
    logger.info(f"令牌刷新成功: {user.id}")
    
    return TokenResponse(
        access_token=access_token,
        refresh_token=new_refresh_token,
        user=UserResponse.model_validate(user)
    )


@router.get("/me", response_model=UserResponse)
def get_me(current_user: dict = Depends(get_current_active_user)):
    """
    获取当前用户信息接口
    
    Args:
        current_user: 当前登录用户
    
    Returns:
        UserResponse: 用户信息
    """
    logger.debug(f"获取用户信息: {current_user.id}")
    return UserResponse.model_validate(current_user)


@router.put("/me", response_model=UserResponse)
def update_me(user_data: UserUpdate, current_user: dict = Depends(get_current_active_user), db: Session = Depends(get_db)):
    """
    更新当前用户信息接口
    
    Args:
        user_data: 用户更新数据（昵称、手机号）
        current_user: 当前登录用户
        db: 数据库会话
    
    Returns:
        UserResponse: 更新后的用户信息
    """
    logger.info(f"更新用户信息: {current_user.id}")
    
    user = UserService.update_user(db, current_user.id, user_data)
    logger.info(f"用户信息更新成功: {current_user.id}")
    
    return UserResponse.model_validate(user)


@router.post("/logout")
def logout(credentials: Optional[HTTPAuthorizationCredentials] = Depends(security)):
    """用户退出登录接口，将令牌加入黑名单"""
    if credentials:
        add_to_blacklist(credentials.credentials)
        logger.info("用户退出登录，令牌已加入黑名单")
    return {"message": "退出成功"}
