#!/usr/bin/env bash
set -euo pipefail

project_dir=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
backend_dir="$project_dir/backend"
frontend_dir="$project_dir/frontend"

if [[ ! -x "$backend_dir/.venv/bin/python" ||
      ! -s "$backend_dir/.env" ||
      ! -s "$backend_dir/karma_fpgb.db" ||
      ! -x "$frontend_dir/node_modules/.bin/vite" ]]; then
    printf 'La instalación está incompleta. Ejecuta primero ./instalar.sh.\n' >&2
    exit 1
fi

export NVM_DIR="${NVM_DIR:-$HOME/.nvm}"
if [[ -s "$NVM_DIR/nvm.sh" ]]; then
    set +u
    source "$NVM_DIR/nvm.sh"
    nvm use 22 >/dev/null
    set -u
fi
command -v npm >/dev/null || { echo 'Falta npm. Ejecutar instalar.sh.' >&2; exit 1; }
# Cada servidor usa su propio grupo de procesos, incluidos los hijos de npm.
set -m
server_groups=()

stop_servers() {
    if (( ${#server_groups[@]} )); then
        kill -TERM -- "${server_groups[@]}" 2>/dev/null || true
        wait 2>/dev/null || true
    fi
}

trap stop_servers EXIT
trap 'exit 130' INT
trap 'exit 143' TERM

printf 'Iniciando Karma FPGB en http://127.0.0.1:5173. Pulsa Ctrl+C para detenerlo.\n'
(
    cd "$backend_dir"
    exec .venv/bin/python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
) &
server_groups+=("-$!")
(
    cd "$frontend_dir"
    exec npm run dev -- --host 127.0.0.1 --port 5173 --strictPort
) &
server_groups+=("-$!")

wait -n
