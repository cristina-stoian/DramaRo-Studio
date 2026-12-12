#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
command -v node >/dev/null || { echo 'Instalează Node.js LTS (22+)'; exit 1; }
command -v npm >/dev/null || { echo 'npm lipsește'; exit 1; }
command -v python3 >/dev/null || { echo 'Instalează Python 3.11+'; exit 1; }
python3 -c 'import sys; assert sys.version_info >= (3,11), "Python 3.11+ necesar"'
node -e 'if(Number(process.versions.node.split(".")[0])<22)throw Error("Node.js 22+ necesar")'
echo '== Backend Python =='
python3 -m venv backend/.venv
backend/.venv/bin/python -m pip install -r backend/requirements-dev.txt
echo '== Frontend React =='
(cd frontend && npm install && npm run build && npm test)
echo '== Teste backend =='
(cd backend && .venv/bin/python -m pytest -q)
echo 'Instalare finalizată. Rulează bash start.sh'
