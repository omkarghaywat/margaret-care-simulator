@echo off
setlocal
cd /d "%~dp0"
if exist ".venv\Scripts\python.exe" goto :install
set "PY="
py -3 --version >nul 2>&1 && set "PY=py -3"
if not defined PY python --version >nul 2>&1 && set "PY=python"
if not defined PY (
  echo Python 3.10 or newer was not found. Install it from https://www.python.org/downloads/
  echo Tick "Add python.exe to PATH" in the installer, then run this file again.
  pause
  exit /b 1
)
%PY% -m venv .venv
if errorlevel 1 goto :error
:install
".venv\Scripts\python.exe" -m pip install -r requirements.txt
if errorlevel 1 goto :error
start "Margaret Simulator Server" cmd /k ".venv\Scripts\python.exe -m uvicorn main:app --host 127.0.0.1 --port 8000"
echo Waiting for the server to start...
powershell -NoProfile -Command "for($i=0;$i -lt 60;$i++){try{Invoke-RestMethod http://127.0.0.1:8000/api/health -TimeoutSec 2 | Out-Null; exit 0}catch{Start-Sleep 1}}; exit 1"
if errorlevel 1 (
  echo The server did not start. Check the server window for the error.
  pause
  exit /b 1
)
start "" http://127.0.0.1:8000
exit /b 0
:error
echo Dependency installation failed. Check your Python installation and internet connection.
pause
exit /b 1
