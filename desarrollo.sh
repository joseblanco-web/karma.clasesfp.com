#!/usr/bin/env bash
# Gestión local de los servidores de desarrollo de Karma FPGB (Linux/WSL).
set -euo pipefail

ROOT=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
BACKEND="$ROOT/backend"
FRONTEND="$ROOT/frontend"
STATE="$ROOT/.dev-runtime"
umask 077
export KARMA_SERVE_FRONTEND=0
export KARMA_RUNTIME_MODE=development
source "$ROOT/tools/runtime_ports.sh"
mkdir -p "$STATE"

# Cargar NVM si Node.js no está disponible en la sesión actual.
if ! command -v npm >/dev/null 2>&1; then
    export NVM_DIR="${NVM_DIR:-$HOME/.nvm}"
    if [[ -s "$NVM_DIR/nvm.sh" ]]; then
        set +u
        source "$NVM_DIR/nvm.sh"
        nvm use --silent default >/dev/null || true
        set -u
    fi
fi

# Validar PID, grupo y instante de creación para evitar reutilización de PID.
running() {
    local pid born current group port
    [[ -s "$STATE/$1.pid" ]] || return 1
    read -r pid born port < "$STATE/$1.pid" || return 1
    [[ "$pid" =~ ^[0-9]+$ && "$pid" -gt 1 && "$born" =~ ^[0-9]+$ ]] || return 1
    [[ -r "/proc/$pid/stat" ]] || return 1
    read -r group current < <(awk '{sub(/^.*\) /, ""); print $3, $20}' "/proc/$pid/stat" 2>/dev/null) || return 1
    [[ "$group" == "$pid" && "$current" == "$born" ]] && kill -0 "$pid" 2>/dev/null
}

launch() {
    local name=$1 dir=$2 port=$3 pid born
    shift 3
    if running "$name"; then
        printf '%s ya está iniciado.\n' "$name"
        return 0
    fi
    rm -f -- "$STATE/$name.pid"
    # Nueva sesión para poder detener también los procesos hijos.
    (
        cd "$dir"
        exec nohup setsid "$@"
    ) </dev/null >>"$STATE/$name.log" 2>&1 &
    pid=$!
    born=$(awk '{sub(/^.*\) /, ""); print $20}' "/proc/$pid/stat" 2>/dev/null) || {
        printf 'No se pudo iniciar %s. Consultar %s/%s.log\n' "$name" "$STATE" "$name" >&2
        return 1
    }
    printf '%s %s %s\n' "$pid" "$born" "$port" > "$STATE/$name.pid"
    sleep 1
    if ! running "$name"; then
        printf 'Error al iniciar %s. Consultar %s/%s.log\n' "$name" "$STATE" "$name" >&2
        return 1
    fi
    printf '%s iniciado (PID %s).\n' "$name" "$pid"
}

stop_one() {
    local name=$1 pid born port i
    if ! running "$name"; then
        rm -f -- "$STATE/$name.pid"
        printf '%s no está activo.\n' "$name"
        return 0
    fi
    read -r pid born port < "$STATE/$name.pid"
    kill -TERM -- "-$pid" 2>/dev/null || true
    for ((i=0; i<50; i++)); do
        if ! kill -0 -- "-$pid" 2>/dev/null; then
            rm -f -- "$STATE/$name.pid"
            printf '%s detenido.\n' "$name"
            return 0
        fi
        sleep 0.1
    done
    printf '%s: el grupo de procesos sigue presente; revisar con ps -g %s.\n' "$name" "$pid" >&2
    return 1
}

# Los PID anteriores no registraban el puerto y usaban siempre los valores por defecto.
check_running_port() {
    local name=$1 requested=$2 default_port=$3 pid born port
    if running "$name"; then
        read -r pid born port < "$STATE/$name.pid"
        if [[ ${port:-$default_port} != "$requested" ]]; then
            printf '%s está en otro puerto. Detén desarrollo antes de cambiar los puertos.\n' "$name" >&2
            return 1
        fi
    fi
}

start() {
    karma_read_ports --dev || return
    export KARMA_SESSION_COOKIE_PORT="$KARMA_FRONTEND_PORT"
    export KARMA_ALLOWED_ORIGINS="${KARMA_ALLOWED_ORIGINS:-$(karma_default_origins --dev)}"
    check_running_port backend "$KARMA_BACKEND_PORT" 8000 || return
    check_running_port frontend "$KARMA_FRONTEND_PORT" 5173 || return
    [[ -x "$BACKEND/.venv/bin/python" ]] || { echo 'Falta backend/.venv. Ejecutar instalar.sh --dev.' >&2; return 1; }
    [[ -s "$BACKEND/.env" && -s "$BACKEND/karma_fpgb.db" ]] || { echo 'Falta la configuración o la base de datos. Ejecutar instalar.sh --dev.' >&2; return 1; }
    command -v npm >/dev/null || { echo 'Falta Node.js/npm en PATH.' >&2; return 1; }
    [[ -x "$FRONTEND/node_modules/.bin/vite" ]] || { echo 'Faltan dependencias del frontend. Ejecutar npm ci.' >&2; return 1; }
    command -v setsid >/dev/null || { echo 'Falta setsid (util-linux).' >&2; return 1; }
    launch backend "$BACKEND" "$KARMA_BACKEND_PORT" "$BACKEND/.venv/bin/python" -m uvicorn app.main:app --reload --host 127.0.0.1 --port "$KARMA_BACKEND_PORT"
    launch frontend "$FRONTEND" "$KARMA_FRONTEND_PORT" npm run dev -- --host 127.0.0.1 --port "$KARMA_FRONTEND_PORT" --strictPort
    printf '\nAplicación: http://127.0.0.1:%s\nAPI: http://127.0.0.1:%s/docs\nRegistros: %s\n' "$KARMA_FRONTEND_PORT" "$KARMA_BACKEND_PORT" "$STATE"
    echo 'Procesos iniciados; comprobar disponibilidad con ./desarrollo.sh status.'
}

stop() {
    local rc=0
    stop_one frontend || rc=1
    stop_one backend || rc=1
    return "$rc"
}

status() {
    local name pid born port url
    for name in backend frontend; do
        if running "$name"; then
            read -r pid born port < "$STATE/$name.pid"
            printf '%s: activo (PID %s)\n' "$name" "$pid"
            if command -v curl >/dev/null; then
                if [[ "$name" == backend ]]; then
                    url="http://127.0.0.1:${port:-8000}/api/health"
                else
                    url="http://127.0.0.1:${port:-5173}/"
                fi
                if curl -fsS --max-time 2 "$url" >/dev/null 2>&1; then
                    echo '  HTTP: responde correctamente'
                else
                    echo '  HTTP: no disponible todavía; consultar registros'
                fi
            fi
        else
            printf '%s: detenido o no gestionado por este script\n' "$name"
        fi
    done
}

case "${1:-start}" in
    start) start ;;
    stop) stop ;;
    restart) stop && start ;;
    status) status ;;
    logs) touch "$STATE/backend.log" "$STATE/frontend.log"; tail -n 40 -F "$STATE/backend.log" "$STATE/frontend.log" ;;
    *) echo "Uso: $0 {start|stop|restart|status|logs}" >&2; exit 2 ;;
esac
