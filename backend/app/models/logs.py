"""
日志模型模块

定义系统日志的数据模型，支持以下日志类型：
1. API访问日志（记录所有接口调用）
2. 用户操作日志（记录Web端用户交互）
3. 小程序行为日志（记录小程序端用户行为）

采用分级日志系统：INFO、WARN、ERROR
"""

from sqlalchemy import Column, Integer, String, Text, DateTime, Enum, JSON, Float, func
from datetime import datetime
import enum

# 使用共享的Base，确保表被正确创建
from app.core.database import Base


class LogLevel(str, enum.Enum):
    """
    日志级别枚举
    """
    INFO = "info"
    WARN = "warn"
    ERROR = "error"


class LogType(str, enum.Enum):
    """
    日志类型枚举
    """
    API = "api"           # API接口调用
    WEB_OPERATION = "web_operation"  # Web端用户操作
    MINI_APP = "mini_app"  # 小程序端用户行为


class OperationCategory(str, enum.Enum):
    """
    操作分类枚举
    """
    # API相关
    API_REQUEST = "api_request"
    API_RESPONSE = "api_response"
    
    # 认证相关
    LOGIN = "login"
    LOGOUT = "logout"
    REGISTER = "register"
    REFRESH_TOKEN = "refresh_token"
    
    # 页面相关
    PAGE_VIEW = "page_view"
    PAGE_LEAVE = "page_leave"
    
    # 习惯相关
    HABIT_CREATE = "habit_create"
    HABIT_UPDATE = "habit_update"
    HABIT_DELETE = "habit_delete"
    HABIT_CHECKIN = "habit_checkin"
    
    # 待办相关
    TODO_CREATE = "todo_create"
    TODO_UPDATE = "todo_update"
    TODO_DELETE = "todo_delete"
    TODO_COMPLETE = "todo_complete"
    
    # 日记相关
    DIARY_CREATE = "diary_create"
    DIARY_UPDATE = "diary_update"
    DIARY_DELETE = "diary_delete"
    
    # 模板相关
    TEMPLATE_VIEW = "template_view"
    TEMPLATE_APPLY = "template_apply"
    
    # 按钮交互
    BUTTON_CLICK = "button_click"
    FORM_SUBMIT = "form_submit"
    
    # 其他
    OTHER = "other"


class SystemLog(Base):
    """
    系统日志模型
    
    存储所有类型的系统日志，支持结构化查询和分析
    """
    
    __tablename__ = "system_logs"
    
    id = Column(Integer, primary_key=True, index=True)
    
    # 基础信息
    log_level = Column(Enum(LogLevel), nullable=False, default=LogLevel.INFO)
    log_type = Column(Enum(LogType), nullable=False)
    operation_category = Column(Enum(OperationCategory), nullable=False)
    
    # 用户信息
    user_id = Column(Integer, nullable=True)
    user_phone = Column(String(20), nullable=True)
    user_nickname = Column(String(50), nullable=True)
    
    # 请求/操作信息
    request_method = Column(String(10), nullable=True)  # GET, POST, PUT, DELETE
    request_url = Column(String(500), nullable=True)
    request_params = Column(JSON, nullable=True)       # 请求参数
    response_data = Column(JSON, nullable=True)        # 响应数据
    status_code = Column(Integer, nullable=True)       # HTTP状态码或操作状态
    
    # 操作详情
    operation_content = Column(Text, nullable=True)    # 操作描述
    target_id = Column(String(100), nullable=True)     # 操作目标ID（如习惯ID、待办ID，支持字符串）
    target_type = Column(String(50), nullable=True)    # 操作目标类型
    
    # 性能指标
    duration = Column(Float, nullable=True)            # 处理时长（毫秒）
    
    # 设备信息
    device_type = Column(String(20), nullable=True)    # pc, mobile, tablet
    device_model = Column(String(100), nullable=True)  # 设备型号
    os_type = Column(String(20), nullable=True)        # 操作系统
    os_version = Column(String(20), nullable=True)     # 操作系统版本
    browser = Column(String(50), nullable=True)        # 浏览器
    browser_version = Column(String(20), nullable=True)# 浏览器版本
    
    # 网络信息
    ip_address = Column(String(50), nullable=True)     # IP地址
    network_type = Column(String(20), nullable=True)   # network, wifi, 4g, 5g
    user_agent = Column(Text, nullable=True)           # User-Agent
    
    # 地理位置（可选）
    location = Column(String(100), nullable=True)
    
    # 时间信息
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    def __repr__(self):
        return f"<SystemLog(id={self.id}, level={self.log_level}, type={self.log_type}, user={self.user_id})>"
