@echo off
cd /d "%~dp0"

if not exist "logs" mkdir "logs"

for /f %%a in ('powershell -NoProfile -Command "Get-Date -Format 'yyyy-MM-dd_HH-mm-ss'"') do set LOG_TIME=%%a
set LOG_FILE=logs\app_%LOG_TIME%.log

echo ======================================================
echo [CS2 Config Pro] Launcher with Live Logging
echo Log file: %LOG_FILE%
echo ======================================================

echo [LAUNCH] Starting CS2 Config Pro at %date% %time% > "%LOG_FILE%"
python --version >> "%LOG_FILE%" 2>&1

powershell -NoProfile -ExecutionPolicy Bypass -Command "python main.py 2>&1 | Tee-Object -FilePath '%LOG_FILE%' -Append"

if %errorlevel% neq 0 (
    echo.
    echo [ERROR] Application terminated with code %errorlevel%.
    echo Check log file: %LOG_FILE%
    pause
)
