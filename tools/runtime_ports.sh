# Configuración compartida por el instalador y los lanzadores de Linux/WSL.
karma_read_ports() {
    local mode=$1 port variable
    local -a variables=(KARMA_BACKEND_PORT)
    KARMA_BACKEND_PORT=${KARMA_BACKEND_PORT:-8000}
    if [[ $mode == --dev ]]; then
        KARMA_FRONTEND_PORT=${KARMA_FRONTEND_PORT:-5173}
        variables+=(KARMA_FRONTEND_PORT)
    fi
    for variable in "${variables[@]}"; do
        port=${!variable}
        if [[ ! $port =~ ^[1-9][0-9]{0,4}$ ]] || (( port > 65535 )); then
            printf '%s debe ser un puerto entre 1 y 65535.\n' "$variable" >&2
            return 2
        fi
    done
    if [[ $mode == --dev && $KARMA_BACKEND_PORT == "$KARMA_FRONTEND_PORT" ]]; then
        echo 'Desarrollo requiere puertos distintos para el backend y Vite.' >&2
        return 2
    fi
    export "${variables[@]}"
}

karma_default_origins() {
    printf 'http://127.0.0.1:%s,http://localhost:%s' "$KARMA_BACKEND_PORT" "$KARMA_BACKEND_PORT"
    if [[ $1 == --dev ]]; then
        printf ',http://127.0.0.1:%s,http://localhost:%s' "$KARMA_FRONTEND_PORT" "$KARMA_FRONTEND_PORT"
    fi
}
