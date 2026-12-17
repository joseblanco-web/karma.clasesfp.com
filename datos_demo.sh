#!/usr/bin/env bash
# Carga inicial de evaluación. Detener todos los procesos de la aplicación.
set -Eeuo pipefail
umask 077
cd -- "$(dirname -- "${BASH_SOURCE[0]}")"
[[ $# == 0 ]] || { echo 'Uso: bash datos_demo.sh' >&2; exit 1; }
[[ -x backend/.venv/bin/python ]] || { echo 'Ejecutar primero instalar.sh' >&2; exit 1; }
command -v ss >/dev/null
command -v flock >/dev/null
exec 9>backend/.datos_demo.lock
flock -n 9 || { echo 'Otra carga está en ejecución' >&2; exit 1; }
if [[ -n $(ss -H -ltn 'sport = :8000 or sport = :5173') ]]; then
    echo 'Detener la aplicación antes de importar.' >&2; exit 1
fi
backend/.venv/bin/python -u - <<'PY'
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
    if subprocess.check_output(['ss','-H','-ltn','sport = :8000 or sport = :5173'], text=True).strip():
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
print('Carga de demostración completada. Ejecutar ./arrancar.sh')
PY
