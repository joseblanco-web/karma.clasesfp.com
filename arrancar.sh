#!/usr/bin/env bash
set -euo pipefail

project_dir=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
backend_dir="$project_dir/backend"
frontend_dir="$project_dir/frontend"

if (( $# > 1 )); then
    echo 'Uso: bash arrancar.sh [--dev | --eval]' >&2
    exit 2
fi
mode=${1---eval}
case "$mode" in
    --dev|--eval) ;;
    --help) echo 'Uso: bash arrancar.sh [--dev | --eval]'; exit 0 ;;
    *) echo 'Uso: bash arrancar.sh [--dev | --eval]' >&2; exit 2 ;;
esac

if [[ $mode == --eval && ( ! -s "$frontend_dir/dist/index.html" || ! -d "$frontend_dir/dist/assets" ) ]]; then
    echo 'Falta frontend/dist. Extrae el ZIP de evaluación o compila el frontend.' >&2
    exit 1
fi
if [[ ! -x "$backend_dir/.venv/bin/python" ||
      ! -s "$backend_dir/.env" ||
      ! -s "$backend_dir/karma_fpgb.db" ]]; then
    printf 'La instalación está incompleta. Ejecuta bash instalar.sh %s.\n' "$mode" >&2
    exit 1
fi

if [[ $mode == --eval ]]; then
    echo 'Iniciando Karma FPGB en http://127.0.0.1:8000. Pulsa Ctrl+C para detenerlo.'
    cd "$backend_dir"
    export KARMA_SERVE_FRONTEND=1
    export KARMA_ALLOWED_ORIGINS="${KARMA_ALLOWED_ORIGINS:-http://127.0.0.1:8000,http://localhost:8000}"
    exec .venv/bin/python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
fi

if [[ ! -x "$frontend_dir/node_modules/.bin/vite" ]]; then
    echo 'Falta Vite. Ejecuta bash instalar.sh --dev.' >&2
    exit 1
fi
export KARMA_SERVE_FRONTEND=0
export KARMA_RUNTIME_MODE=development
export KARMA_ALLOWED_ORIGINS="${KARMA_ALLOWED_ORIGINS:-http://127.0.0.1:5173,http://localhost:5173,http://127.0.0.1:8000,http://localhost:8000}"
export NVM_DIR="${NVM_DIR:-$HOME/.nvm}"
if [[ -s "$NVM_DIR/nvm.sh" ]]; then
    set +u
    source "$NVM_DIR/nvm.sh"
    nvm use 22 >/dev/null
    set -u
fi
command -v npm >/dev/null || { echo 'Falta npm. Ejecutar instalar.sh --dev.' >&2; exit 1; }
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
    exec .venv/bin/python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
) &
server_groups+=("-$!")
(
    cd "$frontend_dir"
    exec npm run dev -- --host 127.0.0.1 --port 5173 --strictPort
) &
server_groups+=("-$!")

wait -n
