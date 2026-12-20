@echo off
cd /d "%~dp0"
set "PYTHON_CMD=python"
if exist ".venv\Scripts\python.exe" set "PYTHON_CMD=.venv\Scripts\python.exe"
if not exist "frontend\web\node_modules" (
  call npm --prefix frontend\web install
  if errorlevel 1 goto failed
)
curl.exe --noproxy "*" -fsS http://127.0.0.1:8001/health >nul 2>&1
if errorlevel 1 start "DocuLens API" /D "%~dp0" cmd /k ""%PYTHON_CMD%" -m uvicorn backend.main:app --host 127.0.0.1 --port 8001"
curl.exe --noproxy "*" -fsS http://127.0.0.1:5173/ >nul 2>&1
if errorlevel 1 start "DocuLens Web" /D "%~dp0frontend\web" cmd /k "npm run dev -- --port 5173 --strictPort"
timeout /t 4 /nobreak >nul
start "" http://127.0.0.1:5173/
exit /b
:failed
echo Frontend dependency installation failed.
pause
exit /b 1