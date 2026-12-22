#!/usr/bin/env bash
# Genera el ZIP de evaluación desde la revisión actual.
set -euo pipefail

root=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)
cd "$root"
archive=karma-fpgb-PEC3.zip
exec 9<"$root"
flock -n 9 || { echo 'Ya hay un empaquetado en ejecución.' >&2; exit 1; }
status=$(git status --porcelain)
if [[ -n $status ]]; then
    echo 'Registra los cambios en Git antes de generar el ZIP de evaluación.' >&2
    exit 1
fi
if [[ -e $archive || -L $archive || -e $archive.sha256 || -L $archive.sha256 ]]; then
    echo "Ya existe $archive o su huella. Mueve la entrega anterior antes de continuar." >&2
    exit 1
fi
revision=$(git rev-parse HEAD)

export NVM_DIR="${NVM_DIR:-$HOME/.nvm}"
if [[ -s "$NVM_DIR/nvm.sh" ]]; then
    set +u
    source "$NVM_DIR/nvm.sh"
    nvm use 22 >/dev/null
    set -u
fi
command -v npm >/dev/null || { echo 'Se requiere Node.js 22.12 o posterior y npm.' >&2; exit 1; }

stage=$(mktemp -d "$root/.release.XXXXXXXX")
trap 'rm -rf -- "$stage"' EXIT
git archive --prefix=karma-fpgb/ "$revision" | tar -xf - -C "$stage"
printf '%s\n' "$revision" > "$stage/karma-fpgb/REVISION"
(
    cd "$stage/karma-fpgb/frontend"
    npm ci --engine-strict
    npm run build
    rm -rf -- node_modules
    find . -maxdepth 1 -name '*.tsbuildinfo' -type f -delete
)

python3 - "$stage" "$archive" <<'PYTHON'
import shutil
import sys
from pathlib import Path
from zipfile import ZipFile

stage = Path(sys.argv[1])
project = stage / "karma-fpgb"

# El ZIP contiene el snapshot versionado y los recursos de Vite.
for path in project.rglob("*"):
    if (
        path.is_symlink()
        or path.name in {".git", ".venv", "venv", "node_modules", "private_backups", "backups"}
        or (path.name.startswith(".env") and path.name != ".env.example")
        or path.suffix in {".db", ".sqlite", ".sqlite3", ".pem", ".key"}
    ):
        raise SystemExit(f"Archivo no distribuible: {path.relative_to(project)}")

archive = stage / sys.argv[2]
shutil.make_archive(str(archive.with_suffix("")), "zip", stage, project.name)
with ZipFile(archive) as release:
    files = {name.removeprefix("karma-fpgb/") for name in release.namelist()}
    required = {
        "backend/app/main.py", "backend/alembic.ini", "backend/migrations/env.py",
        "backend/requirements.txt", "frontend/package-lock.json",
        "frontend/dist/index.html", "instalar.sh", "arrancar.sh", "README.md",
        "tools/runtime_ports.sh",
        "REVISION", "tools/karma_dades_inicials_anonimizado.xlsx",
        "tools/itaca_anonimizado.xlsx",
    }
    missing = required - files
    if missing:
        raise SystemExit(f"Faltan archivos en el ZIP: {', '.join(sorted(missing))}")
    for directory in ("frontend/src/", "frontend/dist/assets/", "backend/tests/"):
        if not any(name.startswith(directory) and not name.endswith("/") for name in files):
            raise SystemExit(f"Directorio vacío en el ZIP: {directory}")
    if release.testzip() is not None:
        raise SystemExit("El ZIP contiene archivos corruptos.")
PYTHON

(cd "$stage" && sha256sum "$archive" > "$archive.sha256")
mv -- "$stage/$archive" "$stage/$archive.sha256" "$root/"
printf 'Entrega generada: %s/%s y su huella SHA-256.\n' "$root" "$archive"
