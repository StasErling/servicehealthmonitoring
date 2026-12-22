@echo off
setlocal
cd /d "%~dp0"
set PYTHONUTF8=1
if not exist ".venv\Scripts\python.exe" call SETUP-SHM.cmd
if errorlevel 1 goto failed
if not exist frontend\dist\index.html goto failed
curl.exe --noproxy "*" -fsS http://127.0.0.1:8765/api/v1/dashboard >nul 2>nul
if not errorlevel 1 (
  start "" http://127.0.0.1:8765/
  start "" http://127.0.0.1:8765/control
  exit /b 0
)
".venv\Scripts\python.exe" -u stand.py --open
if not errorlevel 1 exit /b 0
:failed
echo Check the errors above. For missing dependencies run SETUP-SHM.cmd
pause
