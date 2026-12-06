@echo off
setlocal
chcp 65001 >nul
cd /d "%~dp0"

set "PY=python"
where py >nul 2>nul && set "PY=py -3"

%PY% --version >nul 2>nul || (
  echo Python 3.10+ не найден. Установите Python и повторите запуск.
  pause
  exit /b 1
)
where npm >nul 2>nul || (
  echo Node.js 20+ не найден. Установите Node.js и повторите запуск.
  pause
  exit /b 1
)

if not exist "backend\.venv\Scripts\python.exe" (
  echo [1/3] Создаю окружение backend...
  %PY% -m venv backend\.venv || (pause & exit /b 1)
)

echo [2/3] Проверяю зависимости...
backend\.venv\Scripts\python -m pip install -q -r backend\requirements.txt || (pause & exit /b 1)

if not exist "frontend\node_modules" (
  echo [3/3] Ставлю зависимости frontend...
  pushd frontend
  call npm install || (popd & pause & exit /b 1)
  popd
)

echo.
echo API:      http://localhost:8000/docs
echo Frontend: http://localhost:5173
echo.

start "CodeGuide API" /d "%~dp0backend" cmd /k ".venv\Scripts\python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload"
start "CodeGuide Web" /d "%~dp0frontend" cmd /k "npm run dev"

timeout /t 3 /nobreak >nul
start "" http://localhost:5173
