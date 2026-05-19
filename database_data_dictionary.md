# 极简自律系统 - 数据库数据字典

---

## 📋 目录

1. [用户表 (users)](#1-用户表-users)
2. [习惯表 (habits)](#2-习惯表-habits)
3. [打卡记录表 (checkins)](#3-打卡记录表-checkins)
4. [待办表 (todos)](#4-待办表-todos)
5. [日记表 (diaries)](#5-日记表-diaries)
6. [习惯模板表 (habit_templates)](#6-习惯模板表-habit_templates)
7. [系统日志表 (system_logs)](#7-系统日志表-system_logs)
8. [枚举类型说明](#8-枚举类型说明)

---

## 1. 用户表 (users)

| 字段名 | 类型 | 约束 | 说明 |
| :--- | :--- | :--- | :--- |
| `id` | Integer | PRIMARY KEY, INDEX | 用户唯一标识 |
| `phone` | String(20) | UNIQUE, INDEX, NULLABLE | 用户手机号（登录账号） |
| `nickname` | String(50) | NULLABLE | 用户昵称 |
| `avatar` | String(500) | NULLABLE | 用户头像URL |
| `password_hash` | String(255) | NULLABLE | 密码哈希值 |
| `role` | Enum | DEFAULT: "user" | 用户角色：`user`(普通用户) / `admin`(管理员) |
| `is_active` | Boolean | DEFAULT: true | 是否活跃状态 |
| `wx_openid` | String(100) | UNIQUE, NULLABLE | 微信小程序OpenID |
| `created_at` | DateTime(timezone) | DEFAULT: 当前时间 | 创建时间 |
| `updated_at` | DateTime(timezone) | ON UPDATE | 更新时间 |

**关联关系**：
- 一对多 → `habits`（习惯）
- 一对多 → `todos`（待办）
- 一对多 → `diaries`（日记）

---

## 2. 习惯表 (habits)

| 字段名 | 类型 | 约束 | 说明 |
| :--- | :--- | :--- | :--- |
| `id` | Integer | PRIMARY KEY, INDEX | 习惯唯一标识 |
| `user_id` | Integer | FOREIGN KEY(users.id), NOT NULL | 所属用户ID |
| `name` | String(50) | NOT NULL | 习惯名称 |
| `icon` | String(10) | DEFAULT: "📌" | 习惯图标（emoji） |
| `color` | String(20) | DEFAULT: "#4A90E2" | 习惯颜色（十六进制） |
| `frequency` | Enum | DEFAULT: "daily" | 频率：`daily`(每天) / `weekday`(工作日) / `weekend`(周末) / `weekly`(每周) |
| `target_times` | Integer | DEFAULT: 1 | 每日目标打卡次数 |
| `is_preset` | Boolean | DEFAULT: false | 是否为预设习惯 |
| `is_active` | Boolean | DEFAULT: true | 是否启用 |
| `created_at` | DateTime(timezone) | DEFAULT: 当前时间 | 创建时间 |
| `updated_at` | DateTime(timezone) | ON UPDATE | 更新时间 |

**关联关系**：
- 多对一 ← `User`（用户）
- 一对多 → `Checkin`（打卡记录）

---

## 3. 打卡记录表 (checkins)

| 字段名 | 类型 | 约束 | 说明 |
| :--- | :--- | :--- | :--- |
| `id` | Integer | PRIMARY KEY, INDEX | 打卡记录唯一标识 |
| `habit_id` | Integer | FOREIGN KEY(habits.id), NOT NULL | 所属习惯ID |
| `user_id` | Integer | FOREIGN KEY(users.id), NOT NULL | 所属用户ID |
| `checkin_date` | String(10) | NOT NULL | 打卡日期（格式：YYYY-MM-DD） |
| `checkin_time` | DateTime(timezone) | DEFAULT: 当前时间 | 打卡时间 |
| `sync_status` | String(20) | DEFAULT: "synced" | 同步状态：`synced`(已同步) / `pending`(待同步) |
| `created_at` | DateTime(timezone) | DEFAULT: 当前时间 | 创建时间 |

**关联关系**：
- 多对一 ← `Habit`（习惯）

---

## 4. 待办表 (todos)

| 字段名 | 类型 | 约束 | 说明 |
| :--- | :--- | :--- | :--- |
| `id` | Integer | PRIMARY KEY, INDEX | 待办唯一标识 |
| `user_id` | Integer | FOREIGN KEY(users.id), NOT NULL | 所属用户ID |
| `title` | String(200) | NOT NULL | 待办标题 |
| `description` | Text | NULLABLE | 待办描述 |
| `priority` | Enum | DEFAULT: "medium" | 优先级：`high`(高) / `medium`(中) / `low`(低) |
| `category` | String(50) | NULLABLE | 分类标签 |
| `is_completed` | Boolean | DEFAULT: false | 是否完成 |
| `completed_at` | DateTime(timezone) | NULLABLE | 完成时间 |
| `sync_status` | String(20) | DEFAULT: "synced" | 同步状态 |
| `created_at` | DateTime(timezone) | DEFAULT: 当前时间 | 创建时间 |
| `updated_at` | DateTime(timezone) | ON UPDATE | 更新时间 |

**关联关系**：
- 多对一 ← `User`（用户）

---

## 5. 日记表 (diaries)

| 字段名 | 类型 | 约束 | 说明 |
| :--- | :--- | :--- | :--- |
| `id` | Integer | PRIMARY KEY, INDEX | 日记唯一标识 |
| `user_id` | Integer | FOREIGN KEY(users.id), NOT NULL | 所属用户ID |
| `mood` | String(10) | NOT NULL | 心情状态：`great`(很棒) / `good`(不错) / `okay`(一般) / `bad`(低落) / `terrible`(糟糕) |
| `content` | Text | NOT NULL | 日记内容 |
| `diary_date` | String(10) | NOT NULL | 日记日期（格式：YYYY-MM-DD） |
| `sync_status` | String(20) | DEFAULT: "synced" | 同步状态 |
| `created_at` | DateTime(timezone) | DEFAULT: 当前时间 | 创建时间 |
| `updated_at` | DateTime(timezone) | ON UPDATE | 更新时间 |

**关联关系**：
- 多对一 ← `User`（用户）

---

## 6. 习惯模板表 (habit_templates)

| 字段名 | 类型 | 约束 | 说明 |
| :--- | :--- | :--- | :--- |
| `id` | Integer | PRIMARY KEY, INDEX | 模板唯一标识 |
| `name` | String(50) | NOT NULL | 模板名称 |
| `icon` | String(10) | DEFAULT: "📌" | 模板图标 |
| `color` | String(20) | DEFAULT: "#4A90E2" | 模板颜色 |
| `frequency` | Enum | DEFAULT: "daily" | 默认频率 |
| `is_active` | Boolean | DEFAULT: true | 是否启用 |
| `created_at` | DateTime(timezone) | DEFAULT: 当前时间 | 创建时间 |

---

## 7. 系统日志表 (system_logs)

| 字段名 | 类型 | 约束 | 说明 |
| :--- | :--- | :--- | :--- |
| `id` | Integer | PRIMARY KEY, INDEX | 日志唯一标识 |
| `log_level` | Enum | NOT NULL, DEFAULT: "info" | 日志级别：`info` / `warn` / `error` |
| `log_type` | Enum | NOT NULL | 日志类型：`api`(API调用) / `web_operation`(Web操作) / `mini_app`(小程序) |
| `operation_category` | Enum | NOT NULL | 操作分类（详见下方枚举说明） |
| `user_id` | Integer | NULLABLE | 操作用户ID |
| `user_phone` | String(20) | NULLABLE | 操作用户手机号 |
| `user_nickname` | String(50) | NULLABLE | 操作用户昵称 |
| `request_method` | String(10) | NULLABLE | HTTP方法：GET/POST/PUT/DELETE |
| `request_url` | String(500) | NULLABLE | 请求URL |
| `request_params` | JSON | NULLABLE | 请求参数（JSON格式） |
| `response_data` | JSON | NULLABLE | 响应数据（JSON格式） |
| `status_code` | Integer | NULLABLE | HTTP状态码 |
| `operation_content` | Text | NULLABLE | 操作描述 |
| `target_id` | String(100) | NULLABLE | 操作目标ID |
| `target_type` | String(50) | NULLABLE | 操作目标类型 |
| `duration` | Float | NULLABLE | 处理时长（毫秒） |
| `device_type` | String(20) | NULLABLE | 设备类型：pc/mobile/tablet |
| `device_model` | String(100) | NULLABLE | 设备型号 |
| `os_type` | String(20) | NULLABLE | 操作系统 |
| `os_version` | String(20) | NULLABLE | 操作系统版本 |
| `browser` | String(50) | NULLABLE | 浏览器 |
| `browser_version` | String(20) | NULLABLE | 浏览器版本 |
| `ip_address` | String(50) | NULLABLE | IP地址 |
| `network_type` | String(20) | NULLABLE | 网络类型：wifi/4g/5g |
| `user_agent` | Text | NULLABLE | User-Agent字符串 |
| `location` | String(100) | NULLABLE | 地理位置 |
| `created_at` | DateTime(timezone) | DEFAULT: 当前时间 | 日志时间 |

---

## 8. 枚举类型说明

### 8.1 UserRole（用户角色）

| 值 | 说明 |
| :--- | :--- |
| `user` | 普通用户 |
| `admin` | 管理员 |

### 8.2 HabitFrequency（习惯频率）

| 值 | 说明 |
| :--- | :--- |
| `daily` | 每天 |
| `weekday` | 工作日（周一至周五） |
| `weekend` | 周末（周六至周日） |
| `weekly` | 每周 |

### 8.3 TodoPriority（待办优先级）

| 值 | 说明 |
| :--- | :--- |
| `high` | 高优先级 |
| `medium` | 中优先级 |
| `low` | 低优先级 |

### 8.4 LogLevel（日志级别）

| 值 | 说明 |
| :--- | :--- |
| `info` | 信息级别（正常操作） |
| `warn` | 警告级别（需要关注） |
| `error` | 错误级别（操作失败） |

### 8.5 LogType（日志类型）

| 值 | 说明 |
| :--- | :--- |
| `api` | API接口调用日志 |
| `web_operation` | Web管理后台操作日志 |
| `mini_app` | 小程序端用户行为日志 |

### 8.6 OperationCategory（操作分类）

| 值 | 分类 | 说明 |
| :--- | :--- | :--- |
| `api_request` | API | API请求 |
| `api_response` | API | API响应 |
| `login` | 认证 | 用户登录 |
| `logout` | 认证 | 用户退出 |
| `register` | 认证 | 用户注册 |
| `refresh_token` | 认证 | 刷新令牌 |
| `page_view` | 页面 | 页面访问 |
| `page_leave` | 页面 | 页面离开 |
| `habit_create` | 习惯 | 创建习惯 |
| `habit_update` | 习惯 | 更新习惯 |
| `habit_delete` | 习惯 | 删除习惯 |
| `habit_checkin` | 习惯 | 习惯打卡 |
| `todo_create` | 待办 | 创建待办 |
| `todo_update` | 待办 | 更新待办 |
| `todo_delete` | 待办 | 删除待办 |
| `todo_complete` | 待办 | 完成待办 |
| `diary_create` | 日记 | 创建日记 |
| `diary_update` | 日记 | 更新日记 |
| `diary_delete` | 日记 | 删除日记 |
| `template_view` | 模板 | 查看模板 |
| `template_apply` | 模板 | 应用模板 |
| `button_click` | 交互 | 按钮点击 |
| `form_submit` | 交互 | 表单提交 |
| `other` | 其他 | 其他操作 |

---

## 📊 数据库表关系图

```
users (用户)
├── habits (习惯)      1:N
│   └── checkins (打卡)    1:N
├── todos (待办)       1:N
└── diaries (日记)     1:N

habit_templates (习惯模板) - 独立表

system_logs (系统日志) - 独立表（记录所有操作）
```

---

## 📝 时间字段说明

所有 `created_at` 和 `updated_at` 字段均使用 `DateTime(timezone=True)` 类型，存储**带时区信息的时间**，默认使用东八区（北京时间）。

---

> 📌 **备注**：此数据字典基于后端模型文件自动生成，与数据库实际结构保持一致。