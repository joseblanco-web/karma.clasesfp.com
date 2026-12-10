#!/usr/bin/env python3
"""Empaqueta código fuente seleccionado y esquemas OpenAPI en reports/karma_fpgb_contractes_37_2.zip."""
from __future__ import annotations

import json
import re
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPEC = ROOT / 'backend/openapi.json'
OUT = ROOT / 'reports/karma_fpgb_contractes_37_2.zip'
FRONT_FILES = (
    'frontend/src/components/RoleDashboard.tsx',
    'frontend/src/components/AdminCatalogs.tsx',
    'frontend/src/components/AdminLevelEditor.tsx',
    'frontend/src/components/AdminAcademic.tsx',
    'frontend/src/components/AdminAcademicEditor.tsx',
    'frontend/src/components/AdminSystem.tsx',
    'frontend/src/components/GroupRanking.tsx',
    'frontend/src/api/adminCatalogConfig.ts',
    'frontend/src/api/adminCatalog.ts',
    'frontend/src/api/adminAcademicConfig.ts',
    'frontend/src/api/adminAcademic.ts',
    'frontend/src/api/adminSystemConfig.ts',
    'frontend/src/api/adminSystem.ts',
    'frontend/src/api/groupRanking.ts',
)
BACK_FILES = (
    'backend/app/main.py',
    'backend/app/models.py',
    'backend/app/api/dependencies.py',
)
TARGETS = re.compile(r'/api/(?:admin/(?:behaviors|karma-behaviors|karma_behaviors|levels|karma-levels|karma_levels|system-settings|settings|students|groups|enrollments|teaching-assignments|teaching_assignments|users)|rankings/)')
ROUTER_TOKENS = re.compile(r'(?:KarmaLevel|KarmaBehavior|SystemSettings|TeachingAssignment|\bexpected\b|\bchanges\b|router.*admin|rankings)', re.I)


def within_root(path: Path) -> bool:
    try:
        path.resolve(strict=True).relative_to(ROOT.resolve(strict=True))
        return True
    except (OSError, ValueError):
        return False


def add_source(zf: zipfile.ZipFile, relative: str, report: dict) -> None:
    path = ROOT / relative
    if not path.is_file() or path.is_symlink() or not within_root(path):
        report['missing_files'].append(relative)
        return
    if path.stat().st_size > 400_000:
        report['skipped_files'].append(relative + ' (massa gran)')
        return
    try:
        raw = path.read_bytes()
        raw.decode('utf-8')
    except (OSError, UnicodeError):
        report['skipped_files'].append(relative + ' (no és codi UTF-8)')
        return
    zf.writestr(relative, raw)
    report['included_files'].append(relative)


def public_spec(spec: dict) -> dict:
    """Selecciona las rutas administrativas y conserva los esquemas del contrato."""
    paths = {p: value for p, value in spec.get('paths', {}).items()
             if isinstance(p, str) and TARGETS.search(p) and isinstance(value, dict)}
    # Los componentes describen tipos y campos del contrato.
    components = spec.get('components', {})
    schemas = components.get('schemas', {}) if isinstance(components, dict) else {}
    bodies = components.get('requestBodies', {}) if isinstance(components, dict) else {}
    return {'openapi': spec.get('openapi'), 'paths': paths,
            'components': {'schemas': schemas, 'requestBodies': bodies}}


def report_from_spec(spec: dict) -> dict:
    paths = spec.get('paths', {})
    summary = {}
    for path, operations in paths.items():
        if isinstance(path, str) and TARGETS.search(path) and isinstance(operations, dict):
            summary[path] = [m.upper() for m in ('get','post','put','patch','delete') if m in operations]
    return summary


def main() -> None:
    if not SPEC.is_file():
        raise SystemExit('Falta backend/openapi.json. Executa des de backend: python -m app.scripts.export_openapi')
    try:
        spec = json.loads(SPEC.read_text(encoding='utf-8'))
    except (OSError, ValueError) as err:
        raise SystemExit('No es pot llegir OpenAPI: ' + str(err))
    if not isinstance(spec, dict) or not isinstance(spec.get('paths'), dict):
        raise SystemExit('OpenAPI invàlid: sense paths.')
    report: dict = {'included_files': [], 'missing_files': [], 'skipped_files': [],
                    'routes': report_from_spec(spec),
                    'notes': ["No inclou .env, bases de dades, credencials, dades de l'alumnat ni logs.",
                              'La presència de la ruta no significa que el flux d’interfície funcione.']}
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(OUT, 'w', zipfile.ZIP_DEFLATED) as archive:
        archive.writestr('diagnostic/openapi_administracio_i_ranquing.json',
                         json.dumps(public_spec(spec), ensure_ascii=False, indent=2))
        for relative in FRONT_FILES + BACK_FILES:
            add_source(archive, relative, report)
        api_root = ROOT / 'backend/app/api'
        if api_root.is_dir():
            for router in sorted(api_root.glob('*.py')):
                rel = router.relative_to(ROOT).as_posix()
                if rel in report['included_files'] or not router.is_file() or not within_root(router):
                    continue
                if router.stat().st_size > 400_000:
                    continue
                try:
                    content = router.read_text(encoding='utf-8')
                except (OSError, UnicodeError):
                    continue
                if ROUTER_TOKENS.search(content) and ('@router.' in content or 'APIRouter(' in content):
                    add_source(archive, rel, report)
        schemas_root = ROOT / 'backend/app/schemas'
        if schemas_root.is_dir():
            for schema in sorted(schemas_root.glob('*.py')):
                if not schema.is_file() or not within_root(schema) or schema.stat().st_size > 400_000:
                    continue
                try:
                    content = schema.read_text(encoding='utf-8')
                except (OSError, UnicodeError):
                    continue
                if ROUTER_TOKENS.search(content) or any(n in schema.name.lower() for n in ('admin', 'karma', 'behavior', 'level', 'student', 'settings')):
                    add_source(archive, schema.relative_to(ROOT).as_posix(), report)
        archive.writestr('diagnostic/resum.json', json.dumps(report, ensure_ascii=False, indent=2))
        archive.writestr('diagnostic/AVIS-PRIVACITAT.txt',
                         'Conté codi font i especificacions OpenAPI, NO dades d’alumnes ni la BD.\n'
                         'Revisa el ZIP abans de compartir-lo, especialment si has introduït secrets en el codi font.\n')
    print('PAS 37.2 — Informe creat sense modificar el projecte.')
    print('Arxiu:', OUT)
    print('Fitxers de codi inclosos:', len(report['included_files']))
    print('Rutes rellevants:', len(report['routes']))
    for name in ('/api/admin/behaviors/{behavior_id}', '/api/admin/levels',
                 '/api/admin/system-settings', '/api/rankings/available-groups'):
        print(' ', name, '—', ', '.join(report['routes'].get(name, [])) or 'No detectada')
    print('ATENCIÓ: revisa el ZIP si tens credencials escrites dins del codi font.')

if __name__ == '__main__':
    main()
