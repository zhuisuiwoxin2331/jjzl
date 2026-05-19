# 极简自律 - 项目启动说明

## 项目概述

多端极简生活自律系统，包含：

- **后端服务**：Python FastAPI + SQLAlchemy + MySQL 8.0
- **Web管理端**：Vue3 + Vite + TypeScript + Element Plus
- **微信小程序端**：Vue3 + Vite（聚焦打卡功能）

## 快速启动（Docker 方式）

### 前置条件

- Docker Desktop 已安装并运行
- Git 已安装

### 启动步骤

```bash
# 1. 进入项目根目录
cd TraeJJSHZL

# 2. 启动所有服务（后端 + 数据库）
docker-compose up -d

# 3. 等待服务启动（约30秒）
docker-compose logs -f
```

服务启动后：
- 后端API：http://localhost:8000
- API文档：http://localhost:8000/docs
- Web管理端：需要单独启动（见下方）

## 手动启动

### 1. 数据库准备

```bash
# 方式一：使用已有MySQL
# 创建数据库
CREATE DATABASE jjzl_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

# 执行初始化脚本
mysql -u root -p jjzl_db < database/init.sql

# 方式二：使用Docker启动MySQL
docker run -d --name jjzl_mysql \
  -e MYSQL_ROOT_PASSWORD=rootpassword \
  -e MYSQL_DATABASE=jjzl_db \
  -p 3306:3306 \
  mysql:8.0
```

### 2. 后端服务

```bash
# 进入后端目录
cd backend

# 创建虚拟环境
python -m venv venv

# 激活虚拟环境
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

# 安装依赖
pip install -r requirements.txt

# 复制环境配置
cp .env.example .env
# 编辑 .env 修改数据库连接

# 启动服务
uvicorn app.main:app --reload --port 8000
```

服务启动后访问：http://localhost:8000/docs

### 3. Web管理端

```bash
# 进入Web目录
cd web

# 安装依赖
npm install

# 启动开发服务器
npm run dev
```

访问：http://localhost:3000

默认管理员账号：
- 手机号：13800138000
- 密码：admin123

### 4. 微信小程序端

```bash
# 进入小程序目录
cd miniprogram

# 安装依赖
npm install

# 开发模式
npm run dev
# 构建产物在 dist 目录

# 或直接使用微信开发者工具导入 dist 目录
```

## 项目结构

```
TraeJJSHZL/
├── backend/                 # 后端服务
│   ├── app/
│   │   ├── core/          # 核心配置
│   │   ├── models/         # 数据模型
│   │   ├── schemas/        # Pydantic模型
│   │   ├── services/      # 业务逻辑
│   │   ├── routes/        # API路由
│   │   └── main.py        # 应用入口
│   ├── requirements.txt
│   └── .env.example
├── web/                    # Web管理端
│   ├── src/
│   │   ├── views/         # 页面组件
│   │   ├── layouts/       # 布局组件
│   │   ├── stores/        # Pinia状态
│   │   ├── router/       # 路由配置
│   │   └── main.ts
│   └── package.json
├── miniprogram/            # 微信小程序
│   ├── src/
│   │   ├── pages/        # 页面
│   │   ├── stores/       # 状态管理
│   │   └── utils/        # 工具函数
│   ├── package.json
│   └── vite.config.js
├── database/
│   └── init.sql          # 数据库初始化
├── docker-compose.yml
└── Dockerfile
```

## 接口说明

### 认证接口

| 接口 | 方法 | 说明 |
|-----|------|------|
| /api/v1/auth/register | POST | 用户注册 |
| /api/v1/auth/login | POST | 用户登录 |
| /api/v1/auth/wx-login | POST | 微信登录 |
| /api/v1/auth/refresh | POST | 刷新Token |
| /api/v1/auth/me | GET | 获取当前用户 |

### 习惯接口

| 接口 | 方法 | 说明 |
|-----|------|------|
| /api/v1/habits | GET | 获取习惯列表 |
| /api/v1/habits | POST | 创建习惯 |
| /api/v1/habits/{id} | PUT | 更新习惯 |
| /api/v1/habits/{id} | DELETE | 删除习惯 |
| /api/v1/habits/checkin | POST | 打卡 |
| /api/v1/habits/today/checkins | GET | 今日打卡记录 |

### 待办接口

| 接口 | 方法 | 说明 |
|-----|------|------|
| /api/v1/todos | GET | 获取待办列表 |
| /api/v1/todos | POST | 创建待办 |
| /api/v1/todos/{id} | PUT | 更新待办 |
| /api/v1/todos/{id} | DELETE | 删除待办 |

### 日记接口

| 接口 | 方法 | 说明 |
|-----|------|------|
| /api/v1/diaries | GET | 获取日记列表 |
| /api/v1/diaries | POST | 创建日记 |
| /api/v1/diaries/{id} | DELETE | 删除日记 |

### 统计接口

| 接口 | 方法 | 说明 |
|-----|------|------|
| /api/v1/statistics/overview | GET | 统计概览 |
| /api/v1/statistics/habits/completion-rates | GET | 习惯完成率 |
| /api/v1/statistics/checkin/trend | GET | 打卡趋势 |

### 管理端接口

| 接口 | 方法 | 说明 |
|-----|------|------|
| /api/v1/admin/users | GET | 用户列表 |
| /api/v1/admin/dashboard/stats | GET | 看板数据 |
| /api/v1/admin/habits/templates | GET/POST | 习惯模板 |

## 常见问题

### 1. 数据库连接失败

检查 `.env` 中的 `DATABASE_URL` 是否正确：
```
DATABASE_URL=mysql+pymysql://root:password@localhost:3306/jjzl_db?charset=utf8mb4
```

### 2. 微信小程序无法请求接口

开发环境下需要配置不校验合法域名：
1. 打开微信开发者工具
2. 详情 → 本地设置 → 勾选"不校验合法域名"

### 3. CORS跨域问题

后端已配置CORS允许所有来源，如有问题检查：
- 微信小程序合法域名配置
- Web端Vite代理配置

## 生产部署

### 后端部署

```bash
# 使用Nginx + Gunicorn
pip install gunicorn
gunicorn -w 4 -k uvicorn.workers.UvicornWorker app.main:app
```

### 前端部署

```bash
# Web管理端
cd web
npm run build
# 产物在 dist 目录，使用Nginx部署

# 小程序端
cd miniprogram
npm run build
# 产物在 dist 目录，上传至微信服务器
```

## 技术支持

如有问题请提交Issue。
