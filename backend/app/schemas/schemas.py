"""
数据模型定义模块

该模块使用Pydantic定义所有API请求和响应的数据模型，包括：
- 用户相关模型（UserCreate, UserUpdate, UserResponse）
- 认证相关模型（UserLogin, TokenResponse）
- 习惯相关模型（HabitCreate, HabitUpdate, HabitResponse）
- 打卡相关模型（CheckinCreate, CheckinResponse）
- 待办相关模型（TodoCreate, TodoUpdate, TodoResponse）
- 日记相关模型（DiaryCreate, DiaryResponse）
- 统计相关模型（StatisticsResponse, DashboardStats）
- 模板相关模型（HabitTemplateCreate, HabitTemplateResponse）

同时定义了枚举类型：
- UserRole: 用户角色（普通用户、管理员）
- HabitFrequency: 习惯频率（每天、每周）
- TodoPriority: 待办优先级（高、中、低）
"""

from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
from enum import Enum


class UserRole(str, Enum):
    """用户角色枚举"""
    USER = "user"      # 普通用户
    ADMIN = "admin"    # 管理员


class HabitFrequency(str, Enum):
    """习惯频率枚举"""
    DAILY = "daily"    # 每天
    WEEKDAY = "weekday" # 工作日
    WEEKEND = "weekend" # 周末
    WEEKLY = "weekly"  # 每周


class TodoPriority(str, Enum):
    """待办优先级枚举"""
    HIGH = "high"      # 高优先级
    MEDIUM = "medium"  # 中优先级
    LOW = "low"        # 低优先级


# ==================== 用户相关模型 ====================

class UserBase(BaseModel):
    """用户基础模型"""
    phone: Optional[str] = None     # 用户手机号
    nickname: Optional[str] = None  # 用户昵称
    avatar: Optional[str] = None    # 用户头像URL


class UserCreate(UserBase):
    """用户创建模型"""
    phone: str                       # 用户手机号（必填）
    password: str = Field(min_length=6)  # 用户密码（至少6位）


class UserUpdate(BaseModel):
    """用户更新模型"""
    nickname: Optional[str] = None  # 用户昵称
    phone: Optional[str] = None     # 用户手机号
    avatar: Optional[str] = None    # 用户头像URL


class UserLogin(BaseModel):
    """用户登录模型"""
    phone: str     # 用户手机号
    password: str  # 用户密码


class UserResponse(UserBase):
    """用户响应模型"""
    id: int                 # 用户ID
    role: UserRole          # 用户角色
    is_active: bool         # 用户是否活跃
    created_at: Optional[datetime] = None  # 创建时间

    class Config:
        from_attributes = True  # 支持从ORM模型转换


# ==================== 认证相关模型 ====================

class TokenResponse(BaseModel):
    """令牌响应模型"""
    access_token: str       # 访问令牌
    refresh_token: str      # 刷新令牌
    token_type: str = "bearer"  # 令牌类型
    user: UserResponse      # 用户信息


class RefreshTokenRequest(BaseModel):
    """刷新令牌请求模型"""
    refresh_token: str      # 刷新令牌


# ==================== 习惯相关模型 ====================

class HabitBase(BaseModel):
    """习惯基础模型"""
    name: str = Field(min_length=2, max_length=20)  # 习惯名称（2-20字符）
    icon: str = "📌"       # 习惯图标（默认📌）
    color: str = "#4A90E2" # 习惯颜色（默认蓝色）
    frequency: HabitFrequency = HabitFrequency.DAILY  # 习惯频率（默认每天）
    target_times: int = 1  # 每日目标次数（默认1次）


class HabitCreate(HabitBase):
    """习惯创建模型"""
    pass


class HabitUpdate(BaseModel):
    """习惯更新模型"""
    name: Optional[str] = None                  # 习惯名称
    icon: Optional[str] = None                  # 习惯图标
    color: Optional[str] = None                 # 习惯颜色
    frequency: Optional[HabitFrequency] = None  # 习惯频率
    target_times: Optional[int] = None          # 每日目标次数
    is_active: Optional[bool] = None            # 是否启用


class HabitResponse(HabitBase):
    """习惯响应模型"""
    id: int                 # 习惯ID
    user_id: int            # 用户ID
    is_preset: bool         # 是否为预设习惯
    is_active: bool         # 是否启用
    created_at: Optional[datetime] = None  # 创建时间

    class Config:
        from_attributes = True  # 支持从ORM模型转换


# ==================== 打卡相关模型 ====================

class CheckinCreate(BaseModel):
    """打卡创建模型"""
    habit_id: int   # 习惯ID
    checkin_date: str  # 打卡日期（格式：YYYY-MM-DD）


class CheckinResponse(BaseModel):
    """打卡响应模型"""
    id: int
    habit_id: int
    user_id: int
    checkin_date: str
    checkin_time: Optional[datetime] = None
    sync_status: str
    is_duplicate: bool = False

    class Config:
        from_attributes = True


# ==================== 待办相关模型 ====================

class TodoBase(BaseModel):
    """待办基础模型"""
    title: str = Field(min_length=1, max_length=200)  # 待办标题（1-200字符）
    description: Optional[str] = None  # 待办描述
    priority: TodoPriority = TodoPriority.MEDIUM  # 优先级（默认中等）
    category: Optional[str] = None     # 分类


class TodoCreate(TodoBase):
    """待办创建模型"""
    pass


class TodoUpdate(BaseModel):
    """待办更新模型"""
    title: Optional[str] = None           # 待办标题
    description: Optional[str] = None     # 待办描述
    priority: Optional[TodoPriority] = None  # 优先级
    category: Optional[str] = None       # 分类
    is_completed: Optional[bool] = None  # 是否完成


class TodoResponse(TodoBase):
    """待办响应模型"""
    id: int                      # 待办ID
    user_id: int                 # 用户ID
    is_completed: bool           # 是否完成
    completed_at: Optional[datetime] = None  # 完成时间
    sync_status: str             # 同步状态
    created_at: Optional[datetime] = None  # 创建时间

    class Config:
        from_attributes = True  # 支持从ORM模型转换


# ==================== 日记相关模型 ====================

class DiaryBase(BaseModel):
    """日记基础模型"""
    mood: str                  # 心情状态（如：开心、一般、难过）
    content: str = Field(max_length=500)  # 日记内容（最多500字符）


class DiaryCreate(DiaryBase):
    """日记创建模型"""
    diary_date: str  # 日记日期（格式：YYYY-MM-DD）


class DiaryResponse(DiaryBase):
    """日记响应模型"""
    id: int                      # 日记ID
    user_id: int                 # 用户ID
    diary_date: str              # 日记日期
    sync_status: str             # 同步状态
    created_at: Optional[datetime] = None  # 创建时间

    class Config:
        from_attributes = True  # 支持从ORM模型转换


# ==================== 统计相关模型 ====================

class StatisticsResponse(BaseModel):
    """用户统计响应模型"""
    total_habits: int        # 习惯总数
    today_checkins: int      # 今日打卡次数
    current_streak: int      # 当前连续打卡天数
    longest_streak: int      # 历史最长连续天数
    completion_rate: float   # 习惯完成率
    total_todos: int         # 待办总数
    completed_todos: int     # 已完成待办数
    total_diaries: int       # 日记总数


class DashboardStats(BaseModel):
    """管理员仪表盘统计模型"""
    total_users: int           # 用户总数
    today_active_users: int    # 今日活跃用户数
    today_checkin_rate: float  # 今日打卡率
    total_checkins: int        # 总打卡次数
    habits_distribution: dict  # 习惯分布统计
    checkin_trend: List[dict]  # 打卡趋势数据


# ==================== 模板相关模型 ====================

class HabitTemplateCreate(BaseModel):
    """习惯模板创建模型"""
    name: str                # 模板名称
    icon: str = "📌"         # 模板图标
    color: str = "#4A90E2"   # 模板颜色
    frequency: str = "daily" # 模板频率


class HabitTemplateUpdate(BaseModel):
    """习惯模板更新模型"""
    name: str                # 模板名称
    icon: str                # 模板图标
    color: str               # 模板颜色
    frequency: str           # 模板频率


class HabitTemplateResponse(BaseModel):
    """习惯模板响应模型"""
    id: int                  # 模板ID
    name: str                # 模板名称
    icon: str                # 模板图标
    color: str               # 模板颜色
    frequency: str           # 模板频率

    class Config:
        from_attributes = True  # 支持从ORM模型转换


# ==================== 用户行为追踪相关模型 ====================

class UserLoginDetail(BaseModel):
    """用户登录详情模型"""
    login_time: Optional[datetime] = None  # 登录时间
    ip_address: Optional[str] = None       # 登录IP地址
    device_type: Optional[str] = None      # 设备类型
    login_status: str = "offline"          # 登录状态（online/offline）


class UserCheckinDetail(BaseModel):
    """用户打卡详情模型"""
    id: int                  # 打卡ID
    habit_name: str          # 习惯名称
    habit_icon: str          # 习惯图标
    checkin_date: str        # 打卡日期
    checkin_time: Optional[datetime] = None  # 打卡时间
    checkin_type: str = "normal"  # 打卡类型（normal/补卡）
    checkin_result: str = "success"  # 打卡结果（success/duplicate/failed）


class UserTodoDetail(BaseModel):
    """用户待办详情模型"""
    id: int                  # 待办ID
    title: str               # 待办标题
    description: Optional[str] = None  # 待办描述
    priority: TodoPriority   # 优先级
    is_completed: bool       # 是否完成
    completed_at: Optional[datetime] = None  # 完成时间
    created_at: Optional[datetime] = None    # 创建时间


class UserDiaryDetail(BaseModel):
    """用户日记详情模型"""
    id: int                  # 日记ID
    diary_date: str          # 日记日期
    content: str             # 日记内容
    content_summary: str     # 内容摘要
    mood: str               # 情感标签/心情状态
    created_at: Optional[datetime] = None  # 创建时间


class UserDailyActivity(BaseModel):
    """用户每日活动概览模型"""
    user_id: int             # 用户ID
    user_nickname: str       # 用户昵称
    user_phone: str          # 用户手机号
    login_detail: UserLoginDetail  # 登录详情
    checkins: List[UserCheckinDetail] = []  # 打卡记录列表
    completed_todos: List[UserTodoDetail] = []  # 已完成待办列表
    incomplete_todos: List[UserTodoDetail] = []  # 未完成待办列表
    diaries: List[UserDiaryDetail] = []  # 日记记录列表


class UserActivityResponse(BaseModel):
    """用户活动响应模型"""
    total_users: int = 0     # 查询到的用户数量
    activities: List[UserDailyActivity] = []  # 用户活动列表


class ActivityFilterRequest(BaseModel):
    """活动筛选请求模型"""
    user_id: Optional[int] = None         # 用户ID（可选）
    start_date: Optional[str] = None      # 开始日期（格式：YYYY-MM-DD）
    end_date: Optional[str] = None        # 结束日期（格式：YYYY-MM-DD）
    search_keyword: Optional[str] = None  # 搜索关键词（手机号或昵称）
    skip: int = 0                         # 跳过数量
    limit: int = 100                      # 返回数量限制


class ActivityExportResponse(BaseModel):
    """活动导出响应模型"""
    success: bool = True     # 是否成功
    message: str = ""        # 提示消息
    file_path: Optional[str] = None  # 导出文件路径
    record_count: int = 0    # 导出记录数
