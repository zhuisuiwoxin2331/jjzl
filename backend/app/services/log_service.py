"""
日志服务模块

提供系统日志的记录、查询、导出等功能
支持API访问日志、用户操作日志、小程序行为日志的统一管理
"""

import logging
from datetime import datetime
from sqlalchemy.orm import Session
from sqlalchemy import desc, and_, or_
from typing import Optional, List, Dict, Any
from app.models.logs import SystemLog, LogLevel, LogType, OperationCategory

logger = logging.getLogger(__name__)


class LogService:
    """
    日志服务类
    提供日志记录和查询的核心功能
    """
    
    @staticmethod
    def create_log(
        db: Session,
        log_type: LogType,
        operation_category: OperationCategory,
        log_level: LogLevel = LogLevel.INFO,
        user_id: Optional[int] = None,
        user_phone: Optional[str] = None,
        user_nickname: Optional[str] = None,
        request_method: Optional[str] = None,
        request_url: Optional[str] = None,
        request_params: Optional[Dict] = None,
        response_data: Optional[Dict] = None,
        status_code: Optional[int] = None,
        operation_content: Optional[str] = None,
        target_id: Optional[int] = None,
        target_type: Optional[str] = None,
        duration: Optional[float] = None,
        device_type: Optional[str] = None,
        device_model: Optional[str] = None,
        os_type: Optional[str] = None,
        os_version: Optional[str] = None,
        browser: Optional[str] = None,
        browser_version: Optional[str] = None,
        ip_address: Optional[str] = None,
        network_type: Optional[str] = None,
        user_agent: Optional[str] = None,
        location: Optional[str] = None
    ) -> SystemLog:
        """
        创建日志记录
        
        Args:
            db: 数据库会话
            log_type: 日志类型
            operation_category: 操作分类
            log_level: 日志级别
            user_id: 用户ID
            user_phone: 用户手机号
            user_nickname: 用户昵称
            request_method: 请求方法
            request_url: 请求URL
            request_params: 请求参数
            response_data: 响应数据
            status_code: 状态码
            operation_content: 操作内容描述
            target_id: 操作目标ID
            target_type: 操作目标类型
            duration: 处理时长（毫秒）
            device_type: 设备类型
            device_model: 设备型号
            os_type: 操作系统类型
            os_version: 操作系统版本
            browser: 浏览器
            browser_version: 浏览器版本
            ip_address: IP地址
            network_type: 网络类型
            user_agent: 用户代理
            location: 地理位置
        
        Returns:
            SystemLog: 创建的日志记录
        """
        log_entry = SystemLog(
            log_level=log_level,
            log_type=log_type,
            operation_category=operation_category,
            user_id=user_id,
            user_phone=user_phone,
            user_nickname=user_nickname,
            request_method=request_method,
            request_url=request_url,
            request_params=request_params,
            response_data=response_data,
            status_code=status_code,
            operation_content=operation_content,
            created_at=datetime.now(),
            target_id=target_id,
            target_type=target_type,
            duration=duration,
            device_type=device_type,
            device_model=device_model,
            os_type=os_type,
            os_version=os_version,
            browser=browser,
            browser_version=browser_version,
            ip_address=ip_address,
            network_type=network_type,
            user_agent=user_agent,
            location=location
        )
        
        db.add(log_entry)
        db.commit()
        db.refresh(log_entry)
        
        logger.debug(f"日志记录创建成功: {log_entry.id}")
        return log_entry
    
    @staticmethod
    def log_api_request(
        db: Session,
        request_method: str,
        request_url: str,
        request_params: Optional[Dict] = None,
        user_id: Optional[int] = None,
        user_phone: Optional[str] = None,
        user_nickname: Optional[str] = None,
        ip_address: Optional[str] = None,
        user_agent: Optional[str] = None
    ) -> SystemLog:
        """
        记录API请求日志
        
        Args:
            db: 数据库会话
            request_method: 请求方法
            request_url: 请求URL
            request_params: 请求参数
            user_id: 用户ID
            user_phone: 用户手机号
            user_nickname: 用户昵称
            ip_address: IP地址
            user_agent: 用户代理
        
        Returns:
            SystemLog: 创建的日志记录
        """
        # 如果只有user_id，从数据库查询用户信息
        if user_id and not user_phone:
            try:
                from app.services.user_service import UserService
                user = UserService.get_user_by_id(db, int(user_id))
                if user:
                    user_phone = user.phone
                    user_nickname = user.nickname
            except Exception as e:
                logger.debug(f"查询用户信息失败: {e}")
        
        return LogService.create_log(
            db=db,
            log_type=LogType.API,
            operation_category=OperationCategory.API_REQUEST,
            log_level=LogLevel.INFO,
            user_id=int(user_id) if user_id else None,
            user_phone=user_phone,
            user_nickname=user_nickname,
            request_method=request_method,
            request_url=request_url,
            request_params=request_params,
            ip_address=ip_address,
            user_agent=user_agent
        )
    
    @staticmethod
    def log_api_response(
        db: Session,
        request_method: str,
        request_url: str,
        status_code: int,
        duration: float,
        response_data: Optional[Dict] = None,
        user_id: Optional[int] = None,
        user_phone: Optional[str] = None,
        user_nickname: Optional[str] = None
    ) -> SystemLog:
        """
        记录API响应日志
        
        Args:
            db: 数据库会话
            request_method: 请求方法
            request_url: 请求URL
            status_code: 状态码
            duration: 处理时长（毫秒）
            response_data: 响应数据
            user_id: 用户ID
            user_phone: 用户手机号
            user_nickname: 用户昵称
        
        Returns:
            SystemLog: 创建的日志记录
        """
        log_level = LogLevel.INFO if status_code < 400 else LogLevel.ERROR
        
        return LogService.create_log(
            db=db,
            log_type=LogType.API,
            operation_category=OperationCategory.API_RESPONSE,
            log_level=log_level,
            user_id=user_id,
            user_phone=user_phone,
            user_nickname=user_nickname,
            request_method=request_method,
            request_url=request_url,
            status_code=status_code,
            duration=duration,
            response_data=response_data
        )
    
    @staticmethod
    def log_web_operation(
        db: Session,
        operation_category: OperationCategory,
        operation_content: str,
        user_id: Optional[int] = None,
        user_phone: Optional[str] = None,
        user_nickname: Optional[str] = None,
        target_id: Optional[int] = None,
        target_type: Optional[str] = None,
        device_type: Optional[str] = None,
        browser: Optional[str] = None,
        ip_address: Optional[str] = None,
        user_agent: Optional[str] = None
    ) -> SystemLog:
        """
        记录Web端用户操作日志
        
        Args:
            db: 数据库会话
            operation_category: 操作分类
            operation_content: 操作内容描述
            user_id: 用户ID
            user_phone: 用户手机号
            user_nickname: 用户昵称
            target_id: 操作目标ID
            target_type: 操作目标类型
            device_type: 设备类型
            browser: 浏览器
            ip_address: IP地址
            user_agent: 用户代理
        
        Returns:
            SystemLog: 创建的日志记录
        """
        return LogService.create_log(
            db=db,
            log_type=LogType.WEB_OPERATION,
            operation_category=operation_category,
            log_level=LogLevel.INFO,
            user_id=user_id,
            user_phone=user_phone,
            user_nickname=user_nickname,
            operation_content=operation_content,
            target_id=target_id,
            target_type=target_type,
            device_type=device_type,
            browser=browser,
            ip_address=ip_address,
            user_agent=user_agent
        )
    
    @staticmethod
    def log_mini_app_behavior(
        db: Session,
        operation_category: OperationCategory,
        operation_content: str,
        user_id: Optional[int] = None,
        user_phone: Optional[str] = None,
        user_nickname: Optional[str] = None,
        target_id: Optional[int] = None,
        target_type: Optional[str] = None,
        device_type: Optional[str] = None,
        device_model: Optional[str] = None,
        os_type: Optional[str] = None,
        network_type: Optional[str] = None,
        ip_address: Optional[str] = None,
        location: Optional[str] = None
    ) -> SystemLog:
        """
        记录小程序端用户行为日志
        
        Args:
            db: 数据库会话
            operation_category: 操作分类
            operation_content: 操作内容描述
            user_id: 用户ID
            user_phone: 用户手机号
            user_nickname: 用户昵称
            target_id: 操作目标ID
            target_type: 操作目标类型
            device_type: 设备类型
            device_model: 设备型号
            os_type: 操作系统类型
            network_type: 网络类型
            ip_address: IP地址
            location: 地理位置
        
        Returns:
            SystemLog: 创建的日志记录
        """
        return LogService.create_log(
            db=db,
            log_type=LogType.MINI_APP,
            operation_category=operation_category,
            log_level=LogLevel.INFO,
            user_id=user_id,
            user_phone=user_phone,
            user_nickname=user_nickname,
            operation_content=operation_content,
            target_id=target_id,
            target_type=target_type,
            device_type=device_type,
            device_model=device_model,
            os_type=os_type,
            network_type=network_type,
            ip_address=ip_address,
            location=location
        )
    
    @staticmethod
    def log_error(
        db: Session,
        log_type: LogType,
        operation_category: OperationCategory,
        operation_content: str,
        user_id: Optional[int] = None,
        user_phone: Optional[str] = None,
        request_url: Optional[str] = None,
        status_code: Optional[int] = None,
        ip_address: Optional[str] = None
    ) -> SystemLog:
        """
        记录错误日志
        
        Args:
            db: 数据库会话
            log_type: 日志类型
            operation_category: 操作分类
            operation_content: 错误描述
            user_id: 用户ID
            user_phone: 用户手机号
            request_url: 请求URL
            status_code: 状态码
            ip_address: IP地址
        
        Returns:
            SystemLog: 创建的日志记录
        """
        return LogService.create_log(
            db=db,
            log_type=log_type,
            operation_category=operation_category,
            log_level=LogLevel.ERROR,
            user_id=user_id,
            user_phone=user_phone,
            request_url=request_url,
            status_code=status_code,
            operation_content=operation_content,
            ip_address=ip_address
        )
    
    @staticmethod
    def query_logs(
        db: Session,
        log_level: Optional[LogLevel] = None,
        log_type: Optional[LogType] = None,
        operation_category: Optional[OperationCategory] = None,
        user_id: Optional[int] = None,
        user_phone: Optional[str] = None,
        start_time: Optional[datetime] = None,
        end_time: Optional[datetime] = None,
        status_code: Optional[int] = None,
        request_url: Optional[str] = None,
        page: int = 1,
        page_size: int = 20
    ) -> Dict[str, Any]:
        """
        查询日志记录
        
        Args:
            db: 数据库会话
            log_level: 日志级别过滤
            log_type: 日志类型过滤
            operation_category: 操作分类过滤
            user_id: 用户ID过滤
            user_phone: 用户手机号过滤
            start_time: 开始时间
            end_time: 结束时间
            status_code: 状态码过滤
            request_url: 请求URL过滤（支持模糊匹配）
            page: 页码
            page_size: 每页大小
        
        Returns:
            Dict: 包含数据列表和总数的字典
        """
        query = db.query(SystemLog)
        
        # 应用过滤条件
        if log_level:
            query = query.filter(SystemLog.log_level == log_level)
        
        if log_type:
            query = query.filter(SystemLog.log_type == log_type)
        
        if operation_category:
            query = query.filter(SystemLog.operation_category == operation_category)
        
        if user_id:
            query = query.filter(SystemLog.user_id == user_id)
        
        if user_phone:
            query = query.filter(SystemLog.user_phone == user_phone)
        
        if start_time:
            query = query.filter(SystemLog.created_at >= start_time)
        
        if end_time:
            query = query.filter(SystemLog.created_at <= end_time)
        
        if status_code:
            query = query.filter(SystemLog.status_code == status_code)
        
        if request_url:
            query = query.filter(SystemLog.request_url.like(f"%{request_url}%"))
        
        # 计算总数
        total = query.count()
        
        # 分页
        query = query.order_by(desc(SystemLog.created_at))
        query = query.offset((page - 1) * page_size).limit(page_size)
        
        logs = query.all()
        
        return {
            "data": logs,
            "total": total,
            "page": page,
            "page_size": page_size
        }
    
    @staticmethod
    def get_log_by_id(db: Session, log_id: int) -> Optional[SystemLog]:
        """
        根据ID获取日志记录
        
        Args:
            db: 数据库会话
            log_id: 日志ID
        
        Returns:
            Optional[SystemLog]: 日志记录，如果不存在返回None
        """
        return db.query(SystemLog).filter(SystemLog.id == log_id).first()
    
    @staticmethod
    def delete_log(db: Session, log_id: int) -> bool:
        """
        删除日志记录
        
        Args:
            db: 数据库会话
            log_id: 日志ID
        
        Returns:
            bool: 删除是否成功
        """
        log_entry = db.query(SystemLog).filter(SystemLog.id == log_id).first()
        if log_entry:
            db.delete(log_entry)
            db.commit()
            logger.info(f"日志记录已删除: {log_id}")
            return True
        return False
    
    @staticmethod
    def delete_logs_by_time(db: Session, before_time: datetime) -> int:
        """
        删除指定时间之前的日志记录
        
        Args:
            db: 数据库会话
            before_time: 删除此时间之前的日志
        
        Returns:
            int: 删除的记录数量
        """
        query = db.query(SystemLog).filter(SystemLog.created_at < before_time)
        count = query.count()
        query.delete()
        db.commit()
        logger.info(f"已删除 {count} 条历史日志")
        return count
    
    @staticmethod
    def get_statistics(
        db: Session,
        start_time: Optional[datetime] = None,
        end_time: Optional[datetime] = None
    ) -> Dict[str, Any]:
        """
        获取日志统计信息
        
        Args:
            db: 数据库会话
            start_time: 开始时间
            end_time: 结束时间
        
        Returns:
            Dict: 统计信息
        """
        query = db.query(SystemLog)
        
        if start_time:
            query = query.filter(SystemLog.created_at >= start_time)
        
        if end_time:
            query = query.filter(SystemLog.created_at <= end_time)
        
        total = query.count()
        
        # 按级别统计
        info_count = query.filter(SystemLog.log_level == LogLevel.INFO).count()
        warn_count = query.filter(SystemLog.log_level == LogLevel.WARN).count()
        error_count = query.filter(SystemLog.log_level == LogLevel.ERROR).count()
        
        # 按类型统计
        api_count = query.filter(SystemLog.log_type == LogType.API).count()
        web_count = query.filter(SystemLog.log_type == LogType.WEB_OPERATION).count()
        mini_app_count = query.filter(SystemLog.log_type == LogType.MINI_APP).count()
        
        # 平均响应时间
        duration_avg = db.query(
            SystemLog.duration
        ).filter(
            SystemLog.duration.isnot(None)
        ).with_entities(
            SystemLog.duration
        ).all()
        
        avg_duration = sum(d[0] for d in duration_avg) / len(duration_avg) if duration_avg else 0
        
        return {
            "total": total,
            "by_level": {
                "info": info_count,
                "warn": warn_count,
                "error": error_count
            },
            "by_type": {
                "api": api_count,
                "web": web_count,
                "mini_app": mini_app_count
            },
            "avg_duration": round(avg_duration, 2)
        }
