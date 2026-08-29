@echo off
cd /d "%~dp0"

if not exist "logs" mkdir "logs"

for /f %%a in ('powershell -NoProfile -Command "Get-Date -Format 'yyyy-MM-dd_HH-mm-ss'"') do set LOG_TIME=%%a
set LOG_FILE=logs\dev_debug_%LOG_TIME%.log

echo ======================================================
echo [CS2 Config Pro] DEV DEBUG MODE
echo Log file: %LOG_FILE%
echo ======================================================

echo [DEV DEBUG] Starting at %date% %time% > "%LOG_FILE%"
python --version >> "%LOG_FILE%" 2>&1

powershell -NoProfile -ExecutionPolicy Bypass -Command "python -u main.py 2>&1 | Tee-Object -FilePath '%LOG_FILE%' -Append"

echo.
echo ======================================================
echo [DEV DEBUG] Process exited with code %errorlevel%
echo Full log saved to: %LOG_FILE%
echo ======================================================
pause
