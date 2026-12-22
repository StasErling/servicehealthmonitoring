@echo off
setlocal
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
  if exist "%USERPROFILE%\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe" (
    "%USERPROFILE%\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe" -m venv .venv
  ) else (
    python -m venv .venv
  )
)
".venv\Scripts\python.exe" -m pip install -r requirements.txt || exit /b 1
call npm.cmd install --prefix .runtime --ignore-scripts --no-audit --no-fund @embedded-postgres/windows-x64@17.12.0-beta.19 || exit /b 1
call npm.cmd ci --prefix frontend --no-audit --no-fund || exit /b 1
set VITE_MONITOR_URL=/api/v1/dashboard
set VITE_CHECK_INTERVAL_URL=/api/v1/settings/check-interval
call npm.cmd run build --prefix frontend || exit /b 1
exit /b 0
