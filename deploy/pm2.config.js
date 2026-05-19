// ============================================
// PM2 配置文件 - 极简自律系统
// 使用方法: pm2 start pm2.config.js
// ============================================

module.exports = {
  apps: [{
    name: 'jjzl-backend',
    script: 'venv/bin/uvicorn',
    args: 'app.main:app --host 0.0.0.0 --port 8000',
    cwd: '/opt/jjzl/backend',
    interpreter: 'none',
    
    // 进程管理
    instances: 'max',
    exec_mode: 'cluster',
    
    // 环境变量
    env: {
      NODE_ENV: 'production',
      PYTHONPATH: '/opt/jjzl/backend'
    },
    
    // 日志配置
    log_date_format: 'YYYY-MM-DD HH:mm:ss',
    error_file: '/var/log/jjzl/error.log',
    out_file: '/var/log/jjzl/output.log',
    merge_logs: true,
    
    // 重启策略
    min_uptime: '60s',
    max_restarts: 10,
    restart_delay: 5000,
    
    // 监控
    watch: false,
    max_memory_restart: '500M',
    
    // 部署配置
    deploy: {
      production: {
        user: 'www-data',
        host: 'your-server-ip',
        ref: 'origin/main',
        repo: 'https://github.com/your-repo/jjzl.git',
        path: '/opt/jjzl',
        'post-deploy': 'npm install && npm run build',
        env: {
          NODE_ENV: 'production'
        }
      }
    }
  }]
};