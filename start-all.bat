@echo off
cd /d f:\Projects\TraeJJSHZL

echo Starting backend service...
start "Backend" powershell -Command "cd backend; ..\.venv\Scripts\Activate.ps1; uvicorn app.main:app --reload --port 8000"
timeout /t 3 /nobreak >nul

echo Starting miniprogram service...
start "Miniprogram" powershell -Command "cd miniprogram; npm run dev"
timeout /t 3 /nobreak >nul

echo Starting web service...
start "Web" powershell -Command "cd web; npm run dev"
timeout /t 3 /nobreak >nul

echo All services started!
echo Backend: http://localhost:8000
echo Miniprogram: http://localhost:8081
echo Web: http://localhost:3000
