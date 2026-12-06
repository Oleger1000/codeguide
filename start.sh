#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"

command -v python3 >/dev/null || {
  echo "Нужен Python 3.10+"
  exit 1
}
command -v npm >/dev/null || {
  echo "Нужен Node.js 20+"
  exit 1
}

if [ ! -x "backend/.venv/bin/python" ]; then
  echo "[1/3] Создаю окружение backend..."
  python3 -m venv backend/.venv
fi

echo "[2/3] Проверяю зависимости..."
backend/.venv/bin/python -m pip install -q -r backend/requirements.txt

if [ ! -d "frontend/node_modules" ]; then
  echo "[3/3] Ставлю зависимости frontend..."
  (cd frontend && npm install)
fi

echo
echo "API:      http://localhost:8000/docs"
echo "Frontend: http://localhost:5173"
echo

(cd backend && .venv/bin/python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload) &
BACKEND_PID=$!

cleanup() {
  pkill -P "$BACKEND_PID" 2>/dev/null || true
  kill "$BACKEND_PID" 2>/dev/null || true
}
trap cleanup EXIT INT TERM

cd frontend
npm run dev
