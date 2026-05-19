"""
后端服务启动脚本

使用 uvicorn 启动 FastAPI 服务，绑定到所有网络接口
"""
import subprocess
import sys

def main():
    # 使用 uvicorn 启动服务，绑定到所有网络接口
    cmd = [
        sys.executable, "-m", "uvicorn",
        "app.main:app",
        "--host", "0.0.0.0",  # 绑定到所有网络接口
        "--port", "8000",
        "--reload"  # 开发模式下自动重载
    ]
    
    print(f"启动命令: {' '.join(cmd)}")
    print("后端服务启动中...")
    
    try:
        subprocess.run(cmd, check=True)
    except subprocess.CalledProcessError as e:
        print(f"服务启动失败: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
