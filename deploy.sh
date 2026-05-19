#!/bin/bash

# ============================================
# 极简自律系统 - 自动化部署脚本
# 适用环境：Ubuntu 20.04+ / CentOS 7+
# ============================================

set -e

# 配置参数
APP_NAME="jjzl"
APP_DIR="/opt/jjzl"
BACKEND_DIR="$APP_DIR/backend"
FRONTEND_DIR="$APP_DIR/web"
PYTHON_VENV="$BACKEND_DIR/venv"
NODE_VERSION="18"
MYSQL_USER="jjzl_user"
MYSQL_DB="jjzl_db"

# 颜色输出
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[0;33m'
NC='\033[0m' # No Color

info() {
    echo -e "${GREEN}[INFO] $1${NC}"
}

warn() {
    echo -e "${YELLOW}[WARN] $1${NC}"
}

error() {
    echo -e "${RED}[ERROR] $1${NC}"
    exit 1
}

# ============================================
# 1. 系统环境准备
# ============================================
install_system_deps() {
    info "开始安装系统依赖..."
    
    if [ -f /etc/os-release ]; then
        . /etc/os-release
        if [[ "$ID" == "ubuntu" || "$ID" == "debian" ]]; then
            apt update && apt upgrade -y
            apt install -y python3 python3-pip python3-venv nginx mysql-server git curl
        elif [[ "$ID" == "centos" || "$ID" == "rhel" ]]; then
            yum update -y
            yum install -y python3 python3-pip nginx mariadb-server git curl
            systemctl enable mariadb
            systemctl start mariadb
        else
            error "不支持的操作系统"
        fi
    else
        error "无法识别操作系统"
    fi
    
    info "系统依赖安装完成"
}

# ============================================
# 2. 安装 Node.js
# ============================================
install_nodejs() {
    info "开始安装 Node.js $NODE_VERSION..."
    
    curl -fsSL https://deb.nodesource.com/setup_$NODE_VERSION.x | bash -
    apt install -y nodejs
    
    npm install -g pm2
    
    info "Node.js 安装完成"
}

# ============================================
# 3. 配置数据库
# ============================================
configure_database() {
    info "开始配置数据库..."
    
    # 设置数据库密码（需要用户输入）
    read -s -p "请输入数据库密码: " DB_PASSWORD
    echo
    
    # 创建数据库和用户
    mysql -u root <<EOF
CREATE DATABASE IF NOT EXISTS $MYSQL_DB CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER IF NOT EXISTS '$MYSQL_USER'@'localhost' IDENTIFIED BY '$DB_PASSWORD';
GRANT ALL PRIVILEGES ON $MYSQL_DB.* TO '$MYSQL_USER'@'localhost';
FLUSH PRIVILEGES;
EOF
    
    info "数据库配置完成"
    
    # 保存数据库密码到环境变量文件
    echo "DATABASE_URL=mysql+pymysql://$MYSQL_USER:$DB_PASSWORD@localhost/$MYSQL_DB" > $BACKEND_DIR/.env
    echo "SECRET_KEY=$(openssl rand -hex 32)" >> $BACKEND_DIR/.env
}

# ============================================
# 4. 部署后端服务
# ============================================
deploy_backend() {
    info "开始部署后端服务..."
    
    # 创建项目目录
    mkdir -p $APP_DIR
    
    # 克隆代码（假设代码仓库地址）
    git clone https://github.com/your-repo/jjzl.git $APP_DIR
    
    # 创建 Python 虚拟环境
    python3 -m venv $PYTHON_VENV
    
    # 激活虚拟环境并安装依赖
    source $PYTHON_VENV/bin/activate
    pip install --upgrade pip
    pip install -r $BACKEND_DIR/requirements.txt
    
    # 初始化数据库
    cd $BACKEND_DIR
    python -c "from app.core.database import init_database_charset; init_database_charset()"
    python -c "from app.initial_data import init_default_data; from app.core.database import get_db; db = next(get_db()); init_default_data(db)"
    
    # 创建 systemd 服务
    cat > /etc/systemd/system/jjzl-backend.service <<EOF
[Unit]
Description=JJZL Backend Service
After=network.target mysql.target

[Service]
User=www-data
WorkingDirectory=$BACKEND_DIR
Environment="PATH=$PYTHON_VENV/bin"
ExecStart=$PYTHON_VENV/bin/uvicorn app.main:app --host 0.0.0.0 --port 8000
Restart=always
RestartSec=5

[Install]
WantedBy=multi-user.target
EOF
    
    systemctl daemon-reload
    systemctl enable jjzl-backend
    systemctl start jjzl-backend
    
    deactivate
    info "后端服务部署完成"
}

# ============================================
# 5. 部署前端服务
# ============================================
deploy_frontend() {
    info "开始部署前端服务..."
    
    cd $FRONTEND_DIR
    
    # 安装依赖
    npm install
    
    # 构建生产版本
    npm run build
    
    # 配置 Nginx
    cat > /etc/nginx/sites-available/jjzl.conf <<EOF
server {
    listen 80;
    server_name your-domain.com;

    # 前端静态文件
    location / {
        root $FRONTEND_DIR/dist;
        try_files \$uri \$uri/ /index.html;
    }

    # API 代理
    location /api {
        proxy_pass http://localhost:8000;
        proxy_set_header Host \$host;
        proxy_set_header X-Real-IP \$remote_addr;
        proxy_set_header X-Forwarded-For \$proxy_add_x_forwarded_for;
    }

    # 启用 gzip 压缩
    gzip on;
    gzip_types text/plain text/css application/json application/javascript text/xml application/xml application/xml+rss text/javascript;
}
EOF
    
    ln -s /etc/nginx/sites-available/jjzl.conf /etc/nginx/sites-enabled/
    
    # 测试并重启 Nginx
    nginx -t
    systemctl restart nginx
    
    info "前端服务部署完成"
}

# ============================================
# 6. 配置 HTTPS
# ============================================
configure_https() {
    info "开始配置 HTTPS..."
    
    # 安装 Certbot
    apt install -y certbot python3-certbot-nginx
    
    # 获取证书
    certbot --nginx -d your-domain.com --agree-tos -m your-email@example.com
    
    info "HTTPS 配置完成"
}

# ============================================
# 主部署流程
# ============================================
main() {
    info "============================================"
    info "  极简自律系统 - 自动化部署脚本"
    info "============================================"
    
    # 检查是否为 root 用户
    if [[ $EUID -ne 0 ]]; then
        error "请使用 root 用户运行此脚本"
    fi
    
    # 执行部署步骤
    install_system_deps
    install_nodejs
    configure_database
    deploy_backend
    deploy_frontend
    
    info "============================================"
    info "  部署完成！"
    info "============================================"
    info "请手动配置："
    info "1. 修改 /etc/nginx/sites-available/jjzl.conf 中的域名"
    info "2. 执行 configure_https 函数配置 HTTPS"
    info "3. 配置防火墙规则"
}

# 执行主函数
main "$@"