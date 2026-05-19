#!/bin/bash

# ============================================
# 数据库备份脚本 - 极简自律系统
# 使用方法: ./backup.sh [daily|weekly|monthly]
# ============================================

set -e

# 配置参数
BACKUP_DIR="/opt/jjzl/backups"
MYSQL_USER="jjzl_user"
MYSQL_DB="jjzl_db"
BACKUP_NAME="jjzl_backup"
RETENTION_DAYS=7          # 每日备份保留天数
RETENTION_WEEKS=4         # 每周备份保留周数
RETENTION_MONTHS=3        # 每月备份保留月数

# 创建备份目录
mkdir -p "$BACKUP_DIR/daily"
mkdir -p "$BACKUP_DIR/weekly"
mkdir -p "$BACKUP_DIR/monthly"

# 获取当前日期
DATE=$(date +%Y%m%d)
TIME=$(date +%H%M%S)
DAY_OF_WEEK=$(date +%u)   # 1-7，周一为1
DAY_OF_MONTH=$(date +%d)  # 1-31

# 备份函数
backup_database() {
    local backup_type=$1
    local backup_path="$BACKUP_DIR/$backup_type"
    
    # 创建备份
    mysqldump -u "$MYSQL_USER" -p "$MYSQL_DB" > "$backup_path/${BACKUP_NAME}_${DATE}_${TIME}.sql"
    
    # 压缩备份文件
    gzip "$backup_path/${BACKUP_NAME}_${DATE}_${TIME}.sql"
    
    echo "备份成功: $backup_path/${BACKUP_NAME}_${DATE}_${TIME}.sql.gz"
}

# 清理旧备份
cleanup_backups() {
    local backup_type=$1
    local retention_days=$2
    local backup_path="$BACKUP_DIR/$backup_type"
    
    find "$backup_path" -name "*.sql.gz" -type f -mtime +$retention_days -delete
    echo "已清理 $retention_days 天前的 $backup_type 备份"
}

# 主逻辑
case "$1" in
    daily)
        backup_database "daily"
        cleanup_backups "daily" $RETENTION_DAYS
        ;;
    weekly)
        if [ $DAY_OF_WEEK -eq 7 ]; then  # 周日执行周备份
            backup_database "weekly"
            cleanup_backups "weekly" $((RETENTION_WEEKS * 7))
        else
            echo "今天不是周日，跳过周备份"
        fi
        ;;
    monthly)
        if [ $DAY_OF_MONTH -eq 1 ]; then  # 每月1号执行月备份
            backup_database "monthly"
            cleanup_backups "monthly" $((RETENTION_MONTHS * 30))
        else
            echo "今天不是每月1号，跳过月备份"
        fi
        ;;
    *)
        echo "使用方法: $0 [daily|weekly|monthly]"
        exit 1
        ;;
esac

exit 0