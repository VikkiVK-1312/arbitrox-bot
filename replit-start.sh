#!/usr/bin/env bash
set -e

ROOT_DIR="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT_DIR"

export NEXT_PUBLIC_API_URL=${NEXT_PUBLIC_API_URL:-http://127.0.0.1:8000}
export PORT_FRONTEND=${PORT_FRONTEND:-3000}
export PORT_BACKEND=${PORT_BACKEND:-8000}

if [ ! -d frontend/node_modules ]; then
  echo "Installing frontend packages..."
  cd frontend && npm install && cd ..
fi

if [ ! -d backend/.venv ]; then
  echo "Creating backend venv..."
  cd backend
  python -m venv .venv
  source .venv/bin/activate
  pip install -r requirements.txt
  cd ..
fi

cd backend
source .venv/bin/activate
cp -n .env.example .env || true
uvicorn app.main:app --host 0.0.0.0 --port "$PORT_BACKEND" > /tmp/arbitrox-backend.log 2>&1 &
BACKEND_PID=$!
cd ..

cd frontend
npm run dev -- --hostname 0.0.0.0 --port "$PORT_FRONTEND"
EXIT_CODE=$?
cd ..

kill $BACKEND_PID || true
exit $EXIT_CODE
