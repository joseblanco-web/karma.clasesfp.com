"""Importación controlada de movimientos de ITACA a Karma FPGB. Admite archivos XLSX con bloques «nia» y las cabeceras originales Tipus/Data/Des de/Fins a/Comportament."""
from __future__ import annotations

import argparse
from collections import Counter
from contextlib import closing
from datetime import date, datetime, time, timezone
import json
import re
from pathlib import Path
import sqlite3
import sys
import uuid
import unicodedata
from zoneinfo import ZoneInfo

from openpyxl import load_workbook

TYPES = {'AT': 'NEGATIVE', 'AC': 'NEGATIVE', 'RP': 'POSITIVE', 'R': 'NEGATIVE'}
IGNORED = {'F', 'FJ', 'RJ'}
NAMESPACE = uuid.UUID('34e49ef0-2c0b-4a2e-9d36-7a4e2f9e9453')
LOCAL_TZ = ZoneInfo('Europe/Madrid')


def norm(value):
    # Comparació tolerant a accents, majúscules i espais; les equivalències
    # semàntiques es definixen explícitament, sense coincidència difusa.
    value = ' '.join(str(value or '').split()).casefold()
    return ''.join(ch for ch in unicodedata.normalize('NFD', value)
                   if unicodedata.category(ch) != 'Mn')


# Nom original ITACA -> nom canònic del catàleg Karma FPGB.
# Es comprovarà l'existència, l'activació i el signe del comportament final.
BEHAVIOR_ALIASES = {
    norm('No treballa en classe'): 'No treballa a classe',
    norm('No compleix les normes del centre'): 'No complix les normes del centre',
    norm('No es presenta a examen'): 'No es presenta a un examen',

    norm('Parla, molesta i interromp'): 'Parla, molesta i interromp la classe',
    norm('Utilitza inadequadament les TICS'): 'Utilitza inadequadament les TIC',
    norm('Falta el respecte al professor'): 'Falta al respecte al professorat',
}



def nia_text(value):
    if isinstance(value, int):
        return str(value)
    if isinstance(value, float) and value.is_integer():
        return str(int(value))
    return str(value or '').strip()


def parsed_date(value):
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, date):
        return value
    return datetime.strptime(str(value).strip(), '%d/%m/%Y').date()


def parsed_time(value):
    if isinstance(value, datetime):
        return value.time()
    if isinstance(value, time):
        return value
    if isinstance(value, (int, float)):
        seconds = round(float(value) * 86400)
        if not 0 <= seconds < 86400:
            raise ValueError('Hora numérica incorrecta')
        return time(seconds // 3600, (seconds // 60) % 60, seconds % 60)
    raw = str(value or '').strip()
    for fmt in ('%H:%M:%S', '%H:%M'):
        try:
            return datetime.strptime(raw, fmt).time()
        except ValueError:
            pass
    raise ValueError(f'Hora incorrecta: {raw!r}')


def read_xlsx(path):
    wb = load_workbook(path, read_only=True, data_only=True)
    found = []
    errors = []
    try:
        for ws in wb.worksheets:
            nia = None
            columns = None
            for rownum, cells in enumerate(ws.iter_rows(values_only=True), 1):
                values = list(cells)
                stripped = [norm(v) for v in values]
                if 'nia' in stripped:
                    index = stripped.index('nia')
                    nia = nia_text(values[index + 1]) if len(values) > index + 1 else ''
                    columns = None
                    if not nia:
                        errors.append(f'{ws.title}:{rownum}: NIA vacío')
                    continue
                required = {'tipus', 'data', 'des de', 'fins a', 'comportament'}
                if required.issubset(set(stripped)):
                    columns = {key: stripped.index(key) for key in required}
                    continue
                if not columns or not any(v is not None and str(v).strip() for v in values):
                    continue
                def get(key):
                    index = columns[key]
                    return values[index] if index < len(values) else None
                code = str(get('tipus') or '').strip().upper()
                if not code:
                    continue
                if code in IGNORED:
                    found.append({'sheet': ws.title, 'row': rownum, 'code': code, 'status': 'ignored'})
                    continue
                # Las filas de resumen de ITACA no contienen datos de una incidencia.
                is_summary = code == 'TOTALS' or re.fullmatch(
                    r'(?:AT|AC|RP|R|FJ|RJ|F)\s*=\s*[0-9]+', code
                )
                if is_summary and all(
                    get(field) in (None, '') for field in ('data', 'des de', 'fins a', 'comportament')
                ):
                    continue
                if code not in TYPES:
                    errors.append(f'{ws.title}:{rownum}: código desconocido {code!r}')
                    continue
                try:
                    if not nia:
                        raise ValueError('El bloque no tiene un NIA asociado')
                    d = parsed_date(get('data'))
                    start = parsed_time(get('des de'))
                    end = parsed_time(get('fins a'))
                    if end <= start:
                        raise ValueError('La franja horaria no es válida')
                    behavior = str(get('comportament') or '').strip()
                    if not behavior:
                        raise ValueError('Conducta vacía')
                    found.append({'sheet': ws.title, 'row': rownum, 'code': code,
                                  'nia': nia, 'date': d, 'start': start, 'end': end,
                                  'behavior': behavior, 'status': 'candidate'})
                except (ValueError, TypeError) as exc:
                    errors.append(f'{ws.title}:{rownum}: {exc}')
    finally:
        wb.close()
    return found, errors


def connect(path, readonly):
    mode = 'ro' if readonly else 'rw'
    db = sqlite3.connect(f'file:{path.resolve()}?mode={mode}', uri=True, timeout=8)
    db.row_factory = sqlite3.Row
    db.execute('PRAGMA foreign_keys=ON')
    db.execute('PRAGMA busy_timeout=8000')
    return db


def utc_string(value):
    return value.astimezone(timezone.utc).strftime('%Y-%m-%dT%H:%M:%S.%fZ')


def plan(db, items, teacher_id, demo=False):
    errors = []
    prepared = []
    teacher = db.execute('SELECT id, role, is_active, must_change_password FROM user WHERE id=?',
                         (teacher_id,)).fetchone()
    if not teacher or teacher['role'] != 'TEACHER' or not teacher['is_active'] or (teacher['must_change_password'] and not demo):
        errors.append('El profesor responsable debe tener el rol TEACHER, estar activo y haber completado el cambio de contraseña (salvo carga --demo)')
    behaviors = db.execute('SELECT id, name, type, points, is_active FROM karma_behavior').fetchall()
    lookup = {}
    for b in behaviors:
        lookup.setdefault(norm(b['name']), []).append(b)
    current = db.execute('SELECT current_academic_year FROM system_settings LIMIT 1').fetchone()
    if current is None:
        errors.append('Falta la configuración del curso académico')
    used_keys = set()
    missing = Counter()
    for item in items:
        if item['status'] == 'ignored':
            continue
        source = f"{item['sheet']}:{item['row']}"
        try:
            student = db.execute('SELECT id FROM student WHERE nia=?', (item['nia'],)).fetchone()
            if not student:
                raise ValueError('NIA inexistente')
            enrollments = db.execute('''SELECT e.id FROM enrollment e JOIN "group" g ON g.id=e.group_id
                JOIN teaching_assignment ta ON ta.group_id=g.id AND ta.teacher_user_id=? AND ta.is_active=1
                WHERE e.student_id=? AND e.is_active=1 AND g.is_active=1 AND g.academic_year=?''',
                (teacher_id, student['id'], current['current_academic_year'] if current else '')).fetchall()
            if len(enrollments) != 1:
                raise ValueError(f'Se requiere una única matrícula vigente asignada al profesor (encontradas: {len(enrollments)})')
            original_name = norm(item['behavior'])
            canonical_name = BEHAVIOR_ALIASES.get(original_name, item['behavior'])
            matches = lookup.get(norm(canonical_name), [])
            if len(matches) != 1:
                missing[(item['code'], item['behavior'], canonical_name, len(matches))] += 1
                raise ValueError(f'Conducta ambigua o inexistente ({len(matches)} coincidencias)')
            b = matches[0]
            if not b['is_active'] or b['type'] != TYPES[item['code']]:
                raise ValueError('Conducta inactiva o tipo POSITIVE/NEGATIVE incompatible')
            if (b['points'] > 0) != (b['type'] == 'POSITIVE') or b['points'] == 0:
                raise ValueError('Puntuación incompatible')
            local_dt = datetime.combine(item['date'], item['start'], LOCAL_TZ)
            happened = utc_string(local_dt)
            if happened > utc_string(datetime.now(timezone.utc)):
                raise ValueError('Incidencia con fecha futura')
            # Identitat independent del nom del full, fila, professor o ID de BD.
            fingerprint = json.dumps([item['nia'], item['code'], item['date'].isoformat(),
                item['start'].isoformat(), item['end'].isoformat(), norm(item['behavior'])], ensure_ascii=False)
            key = str(uuid.uuid5(NAMESPACE, fingerprint))
            if key in used_keys:
                raise ValueError('Incidencia duplicada en el mismo archivo')
            used_keys.add(key)
            previous = db.execute('SELECT id FROM karma_transaction WHERE idempotency_key=?', (key,)).fetchone()
            if previous:
                item['status'] = 'already_imported'
                continue
            observation = f"ITACA | {item['code']} | {item['start']:%H:%M}-{item['end']:%H:%M}"
            prepared.append({'source': source, 'enrollment_id': enrollments[0]['id'],
                'behavior_id': b['id'], 'name': b['name'], 'points': b['points'],
                'occurred_at': happened, 'observation': observation, 'key': key})
        except ValueError as exc:
            errors.append(f"{source} (NIA {item['nia']}): {exc}")
    return prepared, errors, missing


def main():
    parser = argparse.ArgumentParser(description='Importador de movimientos de ITACA para Karma FPGB')
    parser.add_argument('--file', type=Path, required=True, help='Archivo Excel .xlsx exportado de ITACA')
    parser.add_argument('--database', type=Path, required=True, help='Ruta explícita de la BD SQLite')
    parser.add_argument('--teacher-id', type=int, required=True, help='ID de usuario del profesor responsable')
    parser.add_argument('--demo', action='store_true', help='Carga histórica de demostración: admite un profesor activo pendiente de cambiar su contraseña, sin modificar la cuenta')
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--dry-run', action='store_true', help='Vista previa (por defecto)')
    mode.add_argument('--execute', action='store_true', help='Registrar movimientos')
    parser.add_argument('--confirm', default='', help='Obligatorio con --execute: IMPORT-ITACA')
    args = parser.parse_args()
    if args.execute and args.confirm != 'IMPORT-ITACA':
        parser.error('Para ejecutar la importación indica --confirm IMPORT-ITACA')
    if args.file.suffix.lower() != '.xlsx' or not args.file.is_file():
        parser.error('Se necesita un archivo Excel .xlsx existente')
    if not args.database.is_file():
        parser.error('La base de datos indicada no existe')
    items, parse_errors = read_xlsx(args.file)
    print(f"Leídos: {len(items)} | omitidos F/FJ/RJ: {sum(x['status']=='ignored' for x in items)}")
    with closing(connect(args.database, readonly=not args.execute)) as db:
        if args.execute:
            db.execute('BEGIN IMMEDIATE')
        try:
            prepared, validation_errors, missing = plan(db, items, args.teacher_id, demo=args.demo)
            errors = parse_errors + validation_errors
            print(f'Candidatos nuevos: {len(prepared)} | ya importados: '
                f"{sum(x['status']=='already_imported' for x in items)} | errores: {len(errors)}")
            if missing:
                print('\n=== CONDUCTAS SIN CORRESPONDENCIA ===')
                print('Código | Veces | Conducta ITACA => Buscada en Karma | Coincidencias')
                for (code, original, canonical, count), total in sorted(
                        missing.items(), key=lambda pair: (-pair[1], pair[0])):
                    print(f'  {code} | {total} | {original} => {canonical} | {count}')
                print(f'Incidencias sin correspondencia: {sum(missing.values())}; '
                      f'conductas distintas: {len(missing)}\n')
            # Les conductes inexistents ja consten en l'informe agrupat.
            # Conservem el detall individual dels altres tipus d'error.
            other_errors = [e for e in errors if 'Conducta ambigua o inexistente' not in e]
            for error in other_errors[:30]:
                print('ERROR:', error, file=sys.stderr)
            if len(other_errors) > 30:
                print(f'... y {len(other_errors)-30} errores más', file=sys.stderr)
            for p in prepared[:12]:
                print(f"  {p['source']} | {p['name']} | {p['points']:+} | {p['occurred_at']} UTC")
            if errors:
                if args.execute:
                    db.rollback()
                print('IMPORTACIÓN BLOQUEADA: resuelve los errores antes de ejecutar --execute.')
                return 2
            if not args.execute:
                print('VISTA PREVIA: la base de datos se conserva intacta.')
                return 0
            now = utc_string(datetime.now(timezone.utc))
            for p in prepared:
                cur = db.execute('''INSERT INTO karma_transaction
                    (enrollment_id, behavior_id, registered_by_user_id, behavior_name_applied,
                     points_applied, occurred_at, created_at, observation, is_cancelled, idempotency_key)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, 0, ?)''',
                    (p['enrollment_id'], p['behavior_id'], args.teacher_id, p['name'],
                     p['points'], p['occurred_at'], now, p['observation'], p['key']))
                entity_id = cur.lastrowid
                new_values = {'enrollment_id': p['enrollment_id'], 'behavior_id': p['behavior_id'],
                    'registered_by_user_id': args.teacher_id, 'points_applied': p['points'],
                    'occurred_at': p['occurred_at'], 'created_at': now, 'source': 'ITACA'}
                db.execute('''INSERT INTO audit_log
                    (user_id, action, entity_type, entity_id, created_at, old_values, new_values)
                    VALUES (?, 'CREATE', 'KarmaTransaction', ?, ?, NULL, ?)''',
                    (args.teacher_id, entity_id, now, json.dumps(new_values, ensure_ascii=False)))
            db.commit()
            print(f'IMPORTACIÓN COMPLETADA: {len(prepared)} movimientos nuevos.')
            return 0
        except Exception:
            if args.execute:
                db.rollback()
            raise


if __name__ == '__main__':
    sys.exit(main())
