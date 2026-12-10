#!/usr/bin/env bash
set -euo pipefail

project_dir=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
backend_dir="$project_dir/backend"

for command in python3 node npm; do
    if ! command -v "$command" >/dev/null 2>&1; then
        printf 'Falta %s. Instálalo antes de continuar.\n' "$command" >&2
        exit 1
    fi
done

printf 'Instalando las dependencias del frontend…\n'
(cd "$project_dir/frontend" && npm ci --engine-strict)

cd "$backend_dir"
if [[ ! -x .venv/bin/python ]]; then
    python3 -m venv .venv
fi

printf 'Instalando las dependencias del backend…\n'
.venv/bin/python -m pip install -r requirements.txt

if [[ ! -e .env ]]; then
    (
        umask 077
        .venv/bin/python - <<'PY'
from pathlib import Path
from secrets import token_urlsafe

with Path(".env").open("x", encoding="utf-8") as env:
    env.write(f"KARMA_SESSION_SECRET={token_urlsafe(48)}\n")
    env.write("KARMA_ALLOWED_ORIGINS=http://127.0.0.1:5173\n")
PY
    )
fi

.venv/bin/python -m alembic upgrade head
.venv/bin/python -m app.scripts.bootstrap_admin

.venv/bin/python - <<'PY'
from sqlalchemy import select

from app.db.session import SessionLocal
from app.models import User

with SessionLocal() as db:
    administrator = db.scalar(
        select(User.id)
        .where(User.role == "ADMINISTRATOR", User.is_active.is_(True))
        .limit(1)
    )
    if administrator is None:
        raise SystemExit("No hay una cuenta administradora activa. Revisa la creación de la cuenta.")
PY

printf 'Instalación completada. Ejecuta ./arrancar.sh desde la raíz para abrir la aplicación.\n'
