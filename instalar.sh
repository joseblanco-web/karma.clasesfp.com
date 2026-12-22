#!/usr/bin/env bash
# Instalación unificada de Karma FPGB en Ubuntu 24.04 LTS.
set -Eeuo pipefail
umask 077
trap 'printf "Error en la línea %s. Instalación interrumpida.\n" "$LINENO" >&2' ERR
fail() { printf '%s\n' "$*" >&2; exit 1; }
usage() { echo 'Uso: bash instalar.sh [--dev | --eval] [--sin-demo] [--rama RAMA (solo clonación en --dev)]'; }
demo=1
mode=
branch=
while (( $# )); do
    case "$1" in
        --dev|--eval)
            [[ -z $mode || $mode == "$1" ]] || fail 'Elige solo un modo.'
            mode=$1; shift ;;
        --sin-demo) demo=0; shift ;;
        --rama) [[ $# -ge 2 && -n $2 ]] || fail 'Falta la rama'; branch=$2; shift 2 ;;
        --help) usage; exit 0 ;;
        *) usage >&2; exit 1 ;;
    esac
done
mode=${mode:---eval}
[[ -z $branch || $mode == --dev ]] || fail '--rama requiere --dev.'
branch=${branch:-main}
[[ $EUID -ne 0 ]] || fail 'Ejecutar como usuario normal, sin sudo delante del script.'
source /etc/os-release
[[ $ID == ubuntu && $VERSION_ID == 24.04 ]] || fail 'Se requiere Ubuntu 24.04 LTS.'
repo=https://github.com/joseblanco-web/karma.clasesfp.com.git
script_dir=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
project="$HOME/karma-fpgb"
clone=1
if [[ -f "$script_dir/backend/requirements.txt" && -f "$script_dir/frontend/package-lock.json" ]]; then
    project=$script_dir
    clone=0
else
    [[ $mode == --dev ]] || fail 'Extrae el ZIP de evaluación y ejecuta su instalar.sh.'
    [[ ! -e "$project" && ! -L "$project" ]] || fail "Ya existe $project. Ejecutar su instalar.sh desde el repositorio."
fi
packages=(ca-certificates python3 python3.12-venv python3-pip python3-dev build-essential sqlite3 iproute2 util-linux)
if [[ $mode == --eval ]]; then
    [[ -s "$project/frontend/dist/index.html" && -d "$project/frontend/dist/assets" ]] ||
        fail 'Falta frontend/dist. Extrae el ZIP de evaluación o compila el frontend.'
else
    packages+=(git curl)
fi
evidence=$(mktemp -d "$HOME/evidencias-reproducibilidad.XXXXXXXX")
printf 'Evidencias: %s\n' "$evidence"
dpkg-query -W > "$evidence/01_paquetes-iniciales.txt"
{ date -Is; cat /etc/os-release; uname -a; } > "$evidence/00_entorno.txt"
# Solo las operaciones del sistema requieren privilegios.
missing=()
for package in "${packages[@]}"; do
    if [[ $(dpkg-query -W -f='${Status}' "$package" 2>/dev/null) != 'install ok installed' ]]; then
        missing+=("$package")
    fi
done
if (( ${#missing[@]} )); then
    sudo apt-get update
    sudo apt-get install -y "${missing[@]}"
fi
if [[ $mode == --dev ]]; then
    export NVM_DIR="${NVM_DIR:-$HOME/.nvm}"
    # NVM y Node se instalan en el espacio del usuario, no mediante APT.
    if [[ ! -s "$NVM_DIR/nvm.sh" ]]; then
        installer=$(mktemp)
        trap 'rm -f -- "$installer"' EXIT
        curl -fsSL https://raw.githubusercontent.com/nvm-sh/nvm/v0.41.0/install.sh -o "$installer"
        PROFILE="$HOME/.bashrc" bash "$installer"
        rm -f -- "$installer"
        trap - EXIT
    fi
    set +u
    source "$NVM_DIR/nvm.sh"
    nvm install 22
    nvm alias default 22
    nvm use 22
    set -u
    # Garantizar que las nuevas sesiones interactivas carguen NVM.
    if ! grep -Fq 'nvm.sh' "$HOME/.bashrc" 2>/dev/null; then
        printf '\nexport NVM_DIR="$HOME/.nvm"\n[ -s "$NVM_DIR/nvm.sh" ] && . "$NVM_DIR/nvm.sh"\n' >> "$HOME/.bashrc"
    fi
    node -e 'const [major,minor]=process.versions.node.split(".").map(Number); if (major !== 22 || minor < 12) process.exit(1)'
fi
python3 -c 'import sys; assert sys.version_info[:2] == (3,12)'
if (( clone )); then
    GIT_TERMINAL_PROMPT=0 git clone --branch "$branch" --single-branch "$repo" "$project"
    # Ejecutar la versión del instalador correspondiente al código clonado.
    cmp -s "${BASH_SOURCE[0]}" "$project/instalar.sh" || fail 'El instalador descargado no coincide con la rama clonada. Revisar la revisión.'
fi
cd "$project"
[[ -f backend/requirements.txt && -f frontend/package-lock.json ]] || fail 'Faltan archivos del proyecto.'
source "$project/tools/runtime_ports.sh"
karma_read_ports "$mode"
export KARMA_ALLOWED_ORIGINS="${KARMA_ALLOWED_ORIGINS:-$(karma_default_origins "$mode")}"
port_filter="sport = :$KARMA_BACKEND_PORT"
if [[ $mode == --dev ]]; then
    port_filter+=" or sport = :$KARMA_FRONTEND_PORT"
fi
command -v ss >/dev/null
command -v flock >/dev/null
exec 9>backend/.datos_demo.lock
flock -n 9 || fail 'Otra instalación está en ejecución'
[[ -z $(ss -H -ltn "$port_filter") ]] || fail "Libera los puertos configurados antes de instalar ($port_filter)."
# No intentar una carga inicial sobre una base existente con datos.
if (( demo )) && [[ -s backend/karma_fpgb.db ]]; then
    python3 - backend/karma_fpgb.db <<'CHECK'
import sqlite3, sys
from pathlib import Path
with sqlite3.connect(Path(sys.argv[1]).resolve().as_uri()+'?mode=ro', uri=True) as db:
    if db.execute("SELECT COUNT(*) FROM user WHERE role <> 'ADMINISTRATOR'").fetchone()[0]:
        raise SystemExit('Base con usuarios existentes: utilizar --sin-demo para conservar los datos.')
    for table in ('student','group','enrollment','teaching_assignment','karma_transaction'):
        if db.execute(f'SELECT COUNT(*) FROM "{table}"').fetchone()[0]:
            raise SystemExit('Base con datos existentes: utilizar --sin-demo.')
CHECK
fi
backend_dir="$project/backend"
if [[ $mode == --dev ]]; then
    printf 'Instalando las dependencias del frontend…\n'
    (cd "$project/frontend" && npm ci --engine-strict)
fi

cd "$backend_dir"
if [[ ! -x .venv/bin/python ]]; then
    python3 -m venv .venv
fi

printf 'Instalando las dependencias del backend…\n'
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m pip check

if [[ ! -e .env ]]; then
    (
        umask 077
        .venv/bin/python - <<'PY'
from os import environ
from pathlib import Path
from secrets import token_urlsafe

with Path(".env").open("x", encoding="utf-8") as env:
    env.write(f"KARMA_SESSION_SECRET={token_urlsafe(48)}\n")
    env.write(f"KARMA_ALLOWED_ORIGINS={environ['KARMA_ALLOWED_ORIGINS']}\n")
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

cd "$project"
if (( demo )); then
backend/.venv/bin/python -u - "$port_filter" <<'PY'
from pathlib import Path
from contextlib import closing
import sqlite3, subprocess, sys, tempfile, os
from alembic.config import Config
from alembic.script import ScriptDirectory
import openpyxl
root = Path.cwd()
backend = root / 'backend'
live = backend / 'karma_fpgb.db'
initial = root / 'tools/karma_dades_inicials_anonimizado.xlsx'
itaca = root / 'tools/itaca_anonimizado.xlsx'
reset = root / 'tools/reset_and_import.py'
importer = root / 'tools/import_itaca.py'
for p in (live, initial, itaca, reset, importer):
    if not p.is_file() or not p.stat().st_size:
        raise SystemExit(f'Archivo ausente o vacío: {p}')

def connect(p, mode='ro'):
    return sqlite3.connect(p.resolve().as_uri() + '?mode=' + mode, uri=True, timeout=8)

def copy(src, dst):
    with closing(connect(src)) as a, closing(sqlite3.connect(dst)) as b:
        a.backup(b)

def verify(db):
    if db.execute('PRAGMA integrity_check').fetchall() != [('ok',)] or db.execute('PRAGMA foreign_key_check').fetchall():
        raise RuntimeError('Integridad SQLite incorrecta')

def admins(db):
    return db.execute("SELECT * FROM user WHERE role='ADMINISTRATOR' ORDER BY id").fetchall()

def pristine(db):
    if db.execute("SELECT COUNT(*) FROM user WHERE role <> 'ADMINISTRATOR'").fetchone()[0]:
        raise RuntimeError('La base ya contiene usuarios no administrativos; carga bloqueada')
    for table in ('student','group','enrollment','teaching_assignment','karma_transaction'):
        if db.execute(f'SELECT COUNT(*) FROM "{table}"').fetchone()[0]:
            raise RuntimeError(f'La tabla {table} contiene datos; carga bloqueada')
    if not db.execute("SELECT COUNT(*) FROM user WHERE role='ADMINISTRATOR' AND is_active=1").fetchone()[0]:
        raise RuntimeError('No existe administrador activo')

def run(script, *args):
    subprocess.run([sys.executable, str(script), *map(str,args)], cwd=root, check=True)

os.chdir(backend)
heads = set(ScriptDirectory.from_config(Config('alembic.ini')).get_heads())
os.chdir(root)
with closing(connect(live)) as db:
    verify(db); pristine(db)
    if not heads or set(r[0] for r in db.execute('SELECT version_num FROM alembic_version')) != heads:
        raise RuntimeError('La base no está en head de Alembic')
    original_admins = admins(db)
backup_dir = backend / 'private_backups'
backup_dir.mkdir(mode=0o700, exist_ok=True)
os.chmod(backup_dir, 0o700)
fd, name = tempfile.mkstemp(prefix='karma_before_demo_', suffix='.db', dir=backup_dir)
os.close(fd)
backup = Path(name)
copy(live, backup)
print(f'Copia de seguridad: {backup}')
with tempfile.TemporaryDirectory(prefix='karma_demo_') as folder:
    stage = Path(folder) / 'demo.db'
    copy(backup, stage)
    with closing(connect(stage)) as db:
        pristine(db); verify(db)
        if admins(db) != original_admins:
            raise RuntimeError('La cuenta administrativa cambió durante la preparación')
    args = ('--file', initial, '--database', stage, '--normalizar-alias')
    run(reset, *args, '--dry-run')
    run(reset, *args, '--execute', '--confirm', 'RESET-KARMA')
    with closing(connect(stage)) as db:
        teachers = db.execute("SELECT id FROM user WHERE role='TEACHER' AND is_active=1 AND email=?", ('je.blanco@edu.gva.es',)).fetchall()
        if len(teachers) != 1:
            raise RuntimeError('No se identifica un único profesor de demostración')
        teacher_id = teachers[0][0]
    args = ('--file', itaca, '--database', stage, '--teacher-id', teacher_id, '--demo')
    run(importer, *args, '--dry-run')
    run(importer, *args, '--execute', '--confirm', 'IMPORT-ITACA')
    with closing(connect(stage)) as db:
        verify(db)
        if admins(db) != original_admins:
            raise RuntimeError('Se ha modificado una cuenta administrativa')
        expected = {'student':17,'group':1,'enrollment':17,'teaching_assignment':1,'karma_behavior':62,'karma_transaction':166}
        for table, count in expected.items():
            actual = db.execute(f'SELECT COUNT(*) FROM "{table}"').fetchone()[0]
            print(f'{table}: {actual}')
            if actual != count:
                raise RuntimeError(f'Recuento inesperado: {table}: {actual} != {count}')
        if db.execute("SELECT COUNT(*) FROM karma_transaction WHERE points_applied > 0").fetchone()[0] != 8 or db.execute("SELECT COUNT(*) FROM karma_transaction WHERE points_applied < 0").fetchone()[0] != 158:
            raise RuntimeError('Distribución de movimientos incorrecta')
        if db.execute('SELECT must_change_password FROM user WHERE id=?',(teacher_id,)).fetchone() != (1,):
            raise RuntimeError('Se ha alterado el cambio obligatorio de contraseña del profesor')
    # Detectar cambios desde la copia inicial; no sustituye detener todos los escritores.
    with closing(connect(live)) as a, closing(connect(backup)) as b:
        if list(a.iterdump()) != list(b.iterdump()):
            raise RuntimeError('La base original ha cambiado durante la carga; no se publica')
    if subprocess.check_output(['ss','-H','-ltn',sys.argv[1]], text=True).strip():
        raise RuntimeError('La aplicación está escuchando; no se publica')
    try:
        with closing(connect(stage)) as a, closing(connect(live,'rw')) as b:
            a.backup(b)
        with closing(connect(live)) as db, closing(connect(stage)) as staged:
            verify(db)
            if list(db.iterdump()) != list(staged.iterdump()):
                raise RuntimeError('La base publicada no coincide con la validada')
    except Exception:
        print(f'Error de publicación; restaurando {backup}', file=sys.stderr)
        with closing(connect(backup)) as a, closing(connect(live,'rw')) as b:
            a.backup(b)
        raise
print('Carga de demostración completada.')
PY
fi
(cd backend && .venv/bin/python - <<'PY'
import sqlite3
from alembic.config import Config
from alembic.script import ScriptDirectory
with sqlite3.connect('karma_fpgb.db') as db:
    assert db.execute('PRAGMA integrity_check').fetchall() == [('ok',)]
    assert not db.execute('PRAGMA foreign_key_check').fetchall()
    heads = set(ScriptDirectory.from_config(Config('alembic.ini')).get_heads())
    assert heads and heads == {r[0] for r in db.execute('SELECT version_num FROM alembic_version')}
    print('SQLite: integridad y claves foráneas correctas; Alembic:', ', '.join(sorted(heads)))
PY
) | tee "$evidence/04_validacion.txt"
dpkg-query -W > "$evidence/02_paquetes-finales.txt"
{
    python3 --version
    backend/.venv/bin/python -m pip --version
    sqlite3 --version
    if [[ $mode == --dev ]]; then
        node --version
        npm --version
    fi
    if [[ -s REVISION ]]; then
        printf 'Revisión del ZIP: %s\n' "$(cat REVISION)"
    elif [[ -e .git ]] && command -v git >/dev/null; then
        git rev-parse HEAD
    fi
} | tee "$evidence/03_versiones.txt"
printf '\nInstalación completada. Evidencias: %s\n  cd "%s"\n' "$evidence" "$project"
if [[ $KARMA_BACKEND_PORT != 8000 || ( $mode == --dev && $KARMA_FRONTEND_PORT != 5173 ) ]]; then
    printf '  export KARMA_BACKEND_PORT=%s' "$KARMA_BACKEND_PORT"
    if [[ $mode == --dev ]]; then
        printf ' KARMA_FRONTEND_PORT=%s' "$KARMA_FRONTEND_PORT"
    fi
    printf '\n'
fi
printf '  bash arrancar.sh %s\n' "$mode"
