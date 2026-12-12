#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
ROOT="$PWD"
[[ -x backend/.venv/bin/python && -d frontend/node_modules ]] || { echo 'Rulează mai întâi bash setup.sh'; exit 1; }
for port in 8000 5173; do
 if command -v lsof >/dev/null && lsof -nP -iTCP:"$port" -sTCP:LISTEN >/dev/null 2>&1; then echo "Portul $port este ocupat. Oprește procesul existent sau verifică README."; exit 1; fi
done
cleanup(){ [[ -z "${BACK_PID:-}" ]] || kill "$BACK_PID" 2>/dev/null || true; }
trap cleanup EXIT
trap 'exit 130' INT
trap 'exit 143' TERM
cd "$ROOT/backend"
.venv/bin/python -m uvicorn studio.main:app --host 127.0.0.1 --port 8000 &
BACK_PID=$!
for _ in $(seq 1 50); do
 if curl -fsS http://127.0.0.1:8000/api/health >/dev/null 2>&1; then break; fi
 kill -0 "$BACK_PID" 2>/dev/null || { echo 'Backendul nu a pornit.'; exit 1; }
 sleep .2
done
curl -fsS http://127.0.0.1:8000/api/health >/dev/null || { echo 'Backend indisponibil'; exit 1; }
echo 'Studio: http://127.0.0.1:5173 · API: http://127.0.0.1:8000/docs'
cd "$ROOT/frontend"
npm run dev
