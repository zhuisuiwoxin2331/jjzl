"""
日志管理路由模块

提供日志查询、统计、导出等功能的API接口
所有接口均需要管理员权限，除了日志上报接口
"""

import logging
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import Optional, List, Dict, Any
from io import StringIO
import csv

from app.core.database import get_db
from app.models.logs import LogLevel, LogType, OperationCategory
from app.models.models import UserRole
from app.services.log_service import LogService
from app.routes.auth import get_current_active_user

logger = logging.getLogger(__name__)

router = APIRouter()


@router.post("/report", response_model=Dict[str, Any])
def report_log(
    log_data: Dict[str, Any],
    db: Session = Depends(get_db)
):
    """
    日志上报接口（公开）
    
    接收前端（Web端或小程序端）上报的用户行为日志
    
    Args:
        log_data: 日志数据
        
    Returns:
        Dict: 上报结果
    """
    try:
        log_type = log_data.get("log_type")
        operation_category = log_data.get("operation_category")
        
        if not log_type or not operation_category:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="缺少必需字段: log_type 和 operation_category"
            )
        
        log_type_enum = LogType(log_type)
        operation_category_enum = OperationCategory(operation_category)
        log_level = LogLevel(log_data.get("log_level", "info"))
        
        LogService.create_log(
            db=db,
            log_type=log_type_enum,
            operation_category=operation_category_enum,
            log_level=log_level,
            user_id=log_data.get("user_id"),
            user_phone=log_data.get("user_phone"),
            user_nickname=log_data.get("user_nickname"),
            request_url=log_data.get("request_url"),
            request_params=log_data.get("request_params"),
            response_data=log_data.get("response_data"),
            status_code=log_data.get("status_code"),
            operation_content=log_data.get("operation_content"),
            target_id=log_data.get("target_id"),
            target_type=log_data.get("target_type"),
            duration=log_data.get("duration"),
            device_type=log_data.get("device_type"),
            device_model=log_data.get("device_model"),
            os_type=log_data.get("os_type"),
            os_version=log_data.get("os_version"),
            browser=log_data.get("browser"),
            browser_version=log_data.get("browser_version"),
            ip_address=log_data.get("ip_address"),
            network_type=log_data.get("network_type"),
            user_agent=log_data.get("user_agent"),
            location=log_data.get("location")
        )
        
        logger.debug(f"日志上报成功: type={log_type}, category={operation_category}")
        
        return {
            "code": 0,
            "message": "上报成功"
        }
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"无效的枚举值: {str(e)}"
        )
    except Exception as e:
        logger.error(f"日志上报失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="日志上报失败"
        )


def get_current_admin(current_user: dict = Depends(get_current_active_user)) -> dict:
    """
    获取当前管理员用户
    """
    logger.debug(f"管理员权限验证: user_id={current_user.id}, role={current_user.role}")
    
    if current_user.role != UserRole.ADMIN:
        logger.warning(f"无管理员权限: user_id={current_user.id}")
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="权限不足，需要管理员权限"
        )
    
    return current_user


@router.get("/", response_model=Dict[str, Any])
def query_logs(
    log_level: Optional[LogLevel] = None,
    log_type: Optional[LogType] = None,
    operation_category: Optional[OperationCategory] = None,
    user_id: Optional[int] = None,
    user_phone: Optional[str] = None,
    start_time: Optional[datetime] = None,
    end_time: Optional[datetime] = None,
    status_code: Optional[int] = None,
    request_url: Optional[str] = None,
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_admin)
):
    """
    查询日志记录
    """
    logger.info(f"管理员 {current_user.id} 查询日志: level={log_level}, type={log_type}")
    
    result = LogService.query_logs(
        db=db,
        log_level=log_level,
        log_type=log_type,
        operation_category=operation_category,
        user_id=user_id,
        user_phone=user_phone,
        start_time=start_time,
        end_time=end_time,
        status_code=status_code,
        request_url=request_url,
        page=page,
        page_size=page_size
    )
    
    logs_data = []
    for log_entry in result["data"]:
        logs_data.append({
            "id": log_entry.id,
            "log_level": log_entry.log_level.value,
            "log_type": log_entry.log_type.value,
            "operation_category": log_entry.operation_category.value,
            "user_id": log_entry.user_id,
            "user_phone": log_entry.user_phone,
            "user_nickname": log_entry.user_nickname,
            "request_method": log_entry.request_method,
            "request_url": log_entry.request_url,
            "request_params": log_entry.request_params,
            "response_data": log_entry.response_data,
            "status_code": log_entry.status_code,
            "operation_content": log_entry.operation_content,
            "target_id": log_entry.target_id,
            "target_type": log_entry.target_type,
            "duration": log_entry.duration,
            "device_type": log_entry.device_type,
            "device_model": log_entry.device_model,
            "os_type": log_entry.os_type,
            "os_version": log_entry.os_version,
            "browser": log_entry.browser,
            "browser_version": log_entry.browser_version,
            "ip_address": log_entry.ip_address,
            "network_type": log_entry.network_type,
            "location": log_entry.location,
            "created_at": log_entry.created_at.strftime('%Y-%m-%d %H:%M:%S') if log_entry.created_at else None
        })
    
    return {
        "code": 0,
        "message": "success",
        "data": {
            "logs": logs_data,
            "total": result["total"],
            "page": result["page"],
            "page_size": result["page_size"],
            "total_pages": (result["total"] + result["page_size"] - 1) // result["page_size"]
        }
    }


@router.get("/statistics", response_model=Dict[str, Any])
def get_log_statistics(
    start_time: Optional[datetime] = None,
    end_time: Optional[datetime] = None,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_admin)
):
    """
    获取日志统计信息
    """
    logger.info(f"管理员 {current_user.id} 查询日志统计")
    
    stats = LogService.get_statistics(db, start_time, end_time)
    
    return {
        "code": 0,
        "message": "success",
        "data": stats
    }


@router.get("/export", response_model=Dict[str, Any])
def export_logs(
    log_level: Optional[LogLevel] = None,
    log_type: Optional[LogType] = None,
    start_time: Optional[datetime] = None,
    end_time: Optional[datetime] = None,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_admin)
):
    """
    导出日志记录为CSV格式
    """
    logger.info(f"管理员 {current_user.id} 导出日志")
    
    result = LogService.query_logs(
        db=db,
        log_level=log_level,
        log_type=log_type,
        start_time=start_time,
        end_time=end_time,
        page=1,
        page_size=10000
    )
    
    output = StringIO()
    writer = csv.writer(output)
    
    headers = [
        "ID", "日志级别", "日志类型", "操作分类", "用户ID", "用户手机号", "用户昵称",
        "请求方法", "请求URL", "请求参数", "响应数据", "状态码", "操作内容",
        "目标ID", "目标类型", "处理时长(ms)", "设备类型", "设备型号",
        "操作系统", "系统版本", "浏览器", "浏览器版本", "IP地址", "网络类型",
        "地理位置", "创建时间"
    ]
    writer.writerow(headers)
    
    for log_entry in result["data"]:
        row = [
            log_entry.id,
            log_entry.log_level.value,
            log_entry.log_type.value,
            log_entry.operation_category.value,
            log_entry.user_id or "",
            log_entry.user_phone or "",
            log_entry.user_nickname or "",
            log_entry.request_method or "",
            log_entry.request_url or "",
            str(log_entry.request_params) if log_entry.request_params else "",
            str(log_entry.response_data) if log_entry.response_data else "",
            log_entry.status_code or "",
            log_entry.operation_content or "",
            log_entry.target_id or "",
            log_entry.target_type or "",
            log_entry.duration or "",
            log_entry.device_type or "",
            log_entry.device_model or "",
            log_entry.os_type or "",
            log_entry.os_version or "",
            log_entry.browser or "",
            log_entry.browser_version or "",
            log_entry.ip_address or "",
            log_entry.network_type or "",
            log_entry.location or "",
            log_entry.created_at.strftime('%Y-%m-%d %H:%M:%S') if log_entry.created_at else ""
        ]
        writer.writerow(row)
    
    csv_content = output.getvalue()
    output.close()
    
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"logs_{timestamp}.csv"
    
    return {
        "code": 0,
        "message": "success",
        "data": {
            "filename": filename,
            "csv_content": csv_content,
            "record_count": result["total"]
        }
    }


@router.delete("/clean", response_model=Dict[str, Any])
def clean_history_logs(
    days: int = Query(30, ge=1),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_admin)
):
    """
    清理历史日志
    """
    before_time = datetime.now() - datetime.timedelta(days=days)
    logger.info(f"管理员 {current_user.id} 清理 {days} 天前的日志")
    
    deleted_count = LogService.delete_logs_by_time(db, before_time)
    
    return {
        "code": 0,
        "message": "success",
        "data": {
            "deleted_count": deleted_count,
            "before_time": before_time.isoformat()
        }
    }


@router.get("/{log_id}", response_model=Dict[str, Any])
def get_log_detail(
    log_id: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_admin)
):
    """
    获取日志详情
    """
    logger.info(f"管理员 {current_user.id} 查询日志详情: {log_id}")
    
    log_entry = LogService.get_log_by_id(db, log_id)
    if not log_entry:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="日志记录不存在"
        )
    
    return {
        "code": 0,
        "message": "success",
        "data": {
            "id": log_entry.id,
            "log_level": log_entry.log_level.value,
            "log_type": log_entry.log_type.value,
            "operation_category": log_entry.operation_category.value,
            "user_id": log_entry.user_id,
            "user_phone": log_entry.user_phone,
            "user_nickname": log_entry.user_nickname,
            "request_method": log_entry.request_method,
            "request_url": log_entry.request_url,
            "request_params": log_entry.request_params,
            "response_data": log_entry.response_data,
            "status_code": log_entry.status_code,
            "operation_content": log_entry.operation_content,
            "target_id": log_entry.target_id,
            "target_type": log_entry.target_type,
            "duration": log_entry.duration,
            "device_type": log_entry.device_type,
            "device_model": log_entry.device_model,
            "os_type": log_entry.os_type,
            "os_version": log_entry.os_version,
            "browser": log_entry.browser,
            "browser_version": log_entry.browser_version,
            "ip_address": log_entry.ip_address,
            "network_type": log_entry.network_type,
            "user_agent": log_entry.user_agent,
            "location": log_entry.location,
            "created_at": log_entry.created_at.strftime('%Y-%m-%d %H:%M:%S') if log_entry.created_at else None
        }
    }


@router.delete("/{log_id}", response_model=Dict[str, Any])
def delete_log(
    log_id: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_admin)
):
    """
    删除日志记录
    """
    logger.info(f"管理员 {current_user.id} 删除日志: {log_id}")
    
    success = LogService.delete_log(db, log_id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="日志记录不存在"
        )
    
    return {
        "code": 0,
        "message": "删除成功"
    }
