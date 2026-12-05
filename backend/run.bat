@echo off
setlocal
chcp 65001 >nul
cd /d "%~dp0"

set "PY=python"
where py >nul 2>nul && set "PY=py -3"

if not exist ".venv\Scripts\python.exe" (
  echo Creating virtual environment...
  %PY% -m venv .venv || exit /b 1
)

call ".venv\Scripts\activate.bat"
python -m pip install --upgrade pip >nul || exit /b 1
python -m pip install -r requirements.txt || exit /b 1

echo.
echo API: http://localhost:8000/docs
echo Press Ctrl+C to stop.
echo.
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
