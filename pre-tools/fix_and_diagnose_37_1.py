#!/usr/bin/env python3
"""Corrige el tipo RankingEntry en groupRanking.ts, inspecciona el menú y escribe diagnostic_admin_ranking_37_1.json a partir del contrato disponible."""
from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TS = ROOT / 'frontend/src/api/groupRanking.ts'
DASH = ROOT / 'frontend/src/components/RoleDashboard.tsx'
SPEC = ROOT / 'backend/openapi.json'
BACKUP = TS.with_name('groupRanking.ts.pre37_1.bak')

ORIGINAL = '''      level_name: item.level_name,
      visual_indicator: item.visual_indicator,'''
REPLACEMENT = '''      level_name: typeof item.level_name === 'string' ? item.level_name : null,
      visual_indicator: typeof item.visual_indicator === 'string' ? item.visual_indicator : null,'''


def fix_ts() -> None:
    if not TS.is_file():
        raise SystemExit(f'ERROR: No existix {TS.relative_to(ROOT)}.')
    content = TS.read_text(encoding='utf-8')
    if REPLACEMENT in content:
        print('  TypeScript: la correcció ja estava aplicada.')
        return
    if content.count(ORIGINAL) != 1:
        raise SystemExit('ERROR: El groupRanking.ts no coincidix amb el pas 37. No he modificat cap fitxer. Puja el fitxer actual.')
    if BACKUP.exists():
        raise SystemExit(f'ERROR: Existix la còpia {BACKUP.name}. No la sobreescric.')
    new = content.replace(ORIGINAL, REPLACEMENT, 1)
    BACKUP.write_text(content, encoding='utf-8')
    TS.write_text(new, encoding='utf-8')
    print('  TypeScript: corregits level_name i visual_indicator.')
    print('  Còpia:', BACKUP.relative_to(ROOT))


def inspect_menu() -> None:
    if not DASH.is_file():
        print('  RoleDashboard.tsx: no disponible.')
        return
    source = DASH.read_text(encoding='utf-8')
    print('  Navegació dels rols:')
    for var in ('ADMIN_ITEMS', 'TEACHER_ITEMS', 'STUDENT_ITEMS'):
        match = re.search(rf'(?ms)^\s*const\s+{var}\s*:[^=]+?=\s*\[(.*?)^\s*\]', source)
        if not match:
            print(f'    {var}: estructura no reconeguda')
        else:
            print(f'    {var}: ' + ('Rànquing PRESENT' if re.search(r"\bid\s*:\s*'ranking'", match.group(1)) else 'RÀNQUING ABSENT'))
    print('  Component GroupRanking:', 'PRESENT' if '<GroupRanking' in source else 'ABSENT')


def resolve(schema: object, spec: dict, depth: int = 0) -> dict:
    if not isinstance(schema, dict) or depth >= 12:
        return {}
    if '$ref' in schema:
        ref = schema['$ref']
        prefix = '#/components/schemas/'
        if isinstance(ref, str) and ref.startswith(prefix):
            key = ref[len(prefix):].replace('~1', '/').replace('~0', '~')
            return resolve(spec.get('components', {}).get('schemas', {}).get(key), spec, depth + 1)
        return {}
    if 'allOf' in schema:
        props: dict = {}
        required: list = []
        for block in schema['allOf']:
            child = resolve(block, spec, depth + 1)
            props.update(child.get('properties', {}))
            required.extend(child.get('required', []))
        props.update(schema.get('properties', {}))
        required.extend(schema.get('required', []))
        return {'type':'object', 'properties':props, 'required': list(dict.fromkeys(required))}
    if 'anyOf' in schema or 'oneOf' in schema:
        branches = [resolve(b, spec, depth+1) for b in schema.get('anyOf', schema.get('oneOf', []))]
        branches = [b for b in branches if b.get('type') != 'null']
        return branches[0] if len(branches) == 1 else {}
    if isinstance(schema.get('type'), list):
        types = [t for t in schema['type'] if t != 'null']
        if len(types) == 1:
            return {**schema, 'type': types[0]}
    return schema


def summarize_operation(spec: dict, op: dict) -> dict:
    body = op.get('requestBody', {})
    if isinstance(body, dict) and isinstance(body.get('$ref'), str):
        prefix = '#/components/requestBodies/'
        if body['$ref'].startswith(prefix):
            body = spec.get('components', {}).get('requestBodies', {}).get(body['$ref'][len(prefix):], {})
    payload = body.get('content', {}).get('application/json', {}).get('schema', {}) if isinstance(body, dict) else {}
    shape = resolve(payload, spec)
    props = shape.get('properties', {})
    required = shape.get('required', [])
    fields = {}
    for name, field_schema in props.items():
        field = resolve(field_schema, spec)
        typ = field.get('type', '?')
        fields[name] = {'type': typ, 'required': name in required}
    return {'fields': fields, 'required': sorted(required), 'has_json_body': isinstance(body, dict) and bool(body.get('content'))}


def diagnose_openapi() -> None:
    if not SPEC.exists():
        print('  OpenAPI: no trobat. Executa python -m app.scripts.export_openapi des de backend.')
        return
    try:
        spec = json.loads(SPEC.read_text(encoding='utf-8'))
    except (ValueError, OSError) as cause:
        print('  OpenAPI: no llegible:', cause)
        return
    if not isinstance(spec.get('paths'), dict):
        print('  OpenAPI: no conté paths.')
        return
    relevant = {}
    for path, operations in spec['paths'].items():
        if not isinstance(operations, dict):
            continue
        if not (path.startswith('/api/rankings/') or re.search(r'/api/admin/(?:karma-levels|karma_levels|levels|behaviors|karma-behaviors|karma_behaviors|system-settings|settings|students|groups|enrollments|teaching-assignments|teaching_assignments)', path)):
            continue
        info = {}
        for verb in ('get', 'post', 'patch', 'put', 'delete'):
            if isinstance(operations.get(verb), dict):
                info[verb.upper()] = summarize_operation(spec, operations[verb])
        if info:
            relevant[path] = info
    report = {'paths': relevant}
    out = ROOT / 'diagnostic_admin_ranking_37_1.json'
    out.write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print('  Informe de rutes:', out.relative_to(ROOT))
    for path, methods in relevant.items():
        print('   ', path, ':', ', '.join(methods))
        for method, op in methods.items():
            if method in ('PATCH', 'PUT', 'POST'):
                print('     ', method, 'obligatoris:', ', '.join(op['required']) or '(cap)')
    for resource, choices in {
        'conductes': ('/api/admin/behaviors', '/api/admin/karma-behaviors', '/api/admin/karma_behaviors'),
        'nivells': ('/api/admin/karma-levels', '/api/admin/levels', '/api/admin/karma_levels'),
        'configuració': ('/api/admin/system-settings', '/api/admin/settings', '/api/admin/system-settings/current'),
        'estudiants': ('/api/admin/students',),
    }.items():
        chosen = next((path for path in choices if path in relevant), None)
        if chosen is None:
            print(f'   {resource}: cap ruta reconeguda en el contracte actual')
        else:
            print(f'   {resource}:', chosen, '=>', ', '.join(relevant[chosen]))


def main() -> None:
    print('PAS 37.1 — Correcció de compilació i diagnòstic:')
    fix_ts()
    inspect_menu()
    diagnose_openapi()
    print('  No s’ha modificat el backend, ni la base de dades, ni cap formulari.')

if __name__ == '__main__':
    main()
