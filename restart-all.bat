@echo off
echo Restarting all services...

call stop-all.bat
timeout /t 2 /nobreak >nul
call start-all.bat

echo All services restarted!
