param(
    [Parameter(Mandatory=$true)]
    [ValidateSet("start", "stop", "restart", "status")]
    [string]$Action
)

$ErrorActionPreference = "SilentlyContinue"

function Stop-Services {
    Write-Host "Stopping all services..." -ForegroundColor Cyan
    Get-Process -Name "uvicorn" -ErrorAction SilentlyContinue | Stop-Process -Force
    Get-Process -Name "python" -ErrorAction SilentlyContinue | Stop-Process -Force
    Get-Process -Name "node" -ErrorAction SilentlyContinue | Stop-Process -Force
    Write-Host "Services stopped" -ForegroundColor Green
}

function Start-Services {
    Write-Host "Starting all services..." -ForegroundColor Cyan
    
    if (-not (Test-Path "logs")) { New-Item -ItemType Directory -Path "logs" | Out-Null }
    
    Write-Host "Starting backend..." -ForegroundColor Gray
    Start-Process -FilePath "cmd.exe" -ArgumentList "/k cd /d f:\Projects\TraeJJSHZL\backend && ..\.venv\Scripts\Activate.bat && uvicorn app.main:app --reload --port 8000"
    Start-Sleep -Seconds 3
    
    Write-Host "Starting miniprogram..." -ForegroundColor Gray
    Start-Process -FilePath "cmd.exe" -ArgumentList "/k cd /d f:\Projects\TraeJJSHZL\miniprogram && npm run dev"
    Start-Sleep -Seconds 3
    
    Write-Host "Starting web..." -ForegroundColor Gray
    Start-Process -FilePath "cmd.exe" -ArgumentList "/k cd /d f:\Projects\TraeJJSHZL\web && npm run dev"
    Start-Sleep -Seconds 3
    
    # Write-Host "All services started!" -ForegroundColor Green
    # Write-Host "Backend: http://localhost:8000"
    # Write-Host "Miniprogram: http://localhost:8081"
    # Write-Host "Web: http://localhost:3000"
}

function Check-Status {
    Write-Host "Checking service status..." -ForegroundColor Cyan
    
    $backend = netstat -ano | Select-String ":8000"
    if ($backend) { Write-Host "Backend: Running (8000)" -ForegroundColor Green }
    else { Write-Host "Backend: Stopped" -ForegroundColor Red }
    
    $miniprogram = netstat -ano | Select-String ":8080"
    if ($miniprogram) { Write-Host "Miniprogram: Running (8080)" -ForegroundColor Green }
    else { Write-Host "Miniprogram: Stopped" -ForegroundColor Red }
    
    $web = netstat -ano | Select-String ":3000"
    if ($web) { Write-Host "Web: Running (3000)" -ForegroundColor Green }
    else {
        $web3001 = netstat -ano | Select-String ":3001"
        if ($web3001) { Write-Host "Web: Running (3001)" -ForegroundColor Green }
        else { Write-Host "Web: Stopped" -ForegroundColor Red }
    }
}

switch ($Action) {
    "start" { Start-Services }
    "stop" { Stop-Services }
    "restart" { Stop-Services; Start-Sleep -Seconds 2; Start-Services }
    "status" { Check-Status }
}
