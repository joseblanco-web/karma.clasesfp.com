"""Genera el cliente del listado de usuarios a partir de OpenAPI e incorpora la vista AdminUsers al panel."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPEC_FILE = ROOT / 'backend' / 'openapi.json'
DASHBOARD = ROOT / 'frontend' / 'src' / 'components' / 'RoleDashboard.tsx'
BACKUP = DASHBOARD.with_name('RoleDashboard.tsx.pas34_1.bak')
CLIENT = ROOT / 'frontend' / 'src' / 'api' / 'adminUsers.ts'
TEMPLATE = ROOT / 'tools' / 'admin_users_template.ts.txt'
IMPORT = "import AdminUsers from './AdminUsers'"
ROUTE_MARKER = "          ) : user.role === 'ADMINISTRATOR' && section === 'movements' ? ("


def fail(message: str) -> None:
    raise SystemExit('ERROR PAS 34.2: ' + message)


def load_route() -> str:
    if not SPEC_FILE.exists():
        fail("Falta backend/openapi.json. Executa: cd backend && python -m app.scripts.export_openapi")
    try:
        schema = json.loads(SPEC_FILE.read_text(encoding='utf-8'))
    except (OSError, ValueError) as exc:
        fail('No es pot llegir OpenAPI: ' + str(exc))
    if not isinstance(schema, dict) or not isinstance(schema.get('paths'), dict):
        fail('El contracte OpenAPI no conté una secció paths vàlida.')

    candidates = [
        path for path, spec in schema['paths'].items()
        if path.rstrip('/') == '/api/admin/users'
        and isinstance(spec, dict)
        and isinstance(spec.get('get'), dict)
    ]
    if len(candidates) != 1:
        admins = [
            f"{method.upper()} {path}"
            for path, methods in schema['paths'].items()
            if path.startswith('/api/admin/') and isinstance(methods, dict)
            for method in methods
            if method in ('get', 'post', 'patch', 'put', 'delete')
        ]
        fail(
            "No puc confirmar GET /api/admin/users en l'OpenAPI. "
            "Rutes administratives disponibles:\n  " + ('\n  '.join(admins) or '(cap)')
        )

    path = candidates[0]
    operation = schema['paths'][path]['get']
    parameters = list(schema['paths'][path].get('parameters', [])) + list(operation.get('parameters', []))
    if any(isinstance(p, dict) and p.get('required') and p.get('in') in ('query', 'header')
           for p in parameters):
        fail('La consulta d’usuaris necessita paràmetres obligatoris. '
             'Revisa el contracte abans de generar el client.')
    if not any(status in operation.get('responses', {}) for status in ('200', '206')):
        fail('La ruta GET d’usuaris no declara una resposta 200/206.')
    return path


def install() -> None:
    route = load_route()
    if not DASHBOARD.exists():
        fail('No existix ' + str(DASHBOARD))
    if not TEMPLATE.exists():
        fail('Falta la plantilla ' + str(TEMPLATE))
    if not (ROOT / 'frontend/src/components/AdminUsers.tsx').exists():
        fail('Falta el component AdminUsers.tsx')

    before = DASHBOARD.read_text(encoding='utf-8')
    already = IMPORT in before
    if already:
        if CLIENT.exists() and route in CLIENT.read_text(encoding='utf-8'):
            print('El pas 34.2 ja està instal·lat i coincideix amb OpenAPI.')
            return
        fail('El panell ja importa AdminUsers però el client no coincidix. No he modificat res.')

    import_marker = "import AdminReports from './AdminReports'"
    for pattern in (import_marker, ROUTE_MARKER):
        count = before.count(pattern)
        if count != 1:
            fail(f"Estructura no reconeguda de RoleDashboard.tsx: {pattern!r} (trobat {count} vegades). "
                 'No he modificat res.')
    if BACKUP.exists():
        fail('Ja existix la còpia de seguretat ' + str(BACKUP) + '. No he modificat res.')
    if CLIENT.exists():
        fail('El fitxer ' + str(CLIENT) + ' ja existix; no el sobreescriuré.')

    after = before.replace(import_marker, import_marker + '\n' + IMPORT, 1)
    after = after.replace(
        ROUTE_MARKER,
        "          ) : user.role === 'ADMINISTRATOR' && section === 'users' ? (\n"
        '            <AdminUsers />\n'
        + ROUTE_MARKER,
        1,
    )
    output = TEMPLATE.read_text(encoding='utf-8').replace(
        '__USERS_ROUTE__', json.dumps(route, ensure_ascii=False)
    )
    BACKUP.write_text(before, encoding='utf-8')
    CLIENT.parent.mkdir(parents=True, exist_ok=True)
    try:
        CLIENT.write_text(output, encoding='utf-8')
        DASHBOARD.write_text(after, encoding='utf-8')
    except OSError as exc:
        DASHBOARD.write_text(before, encoding='utf-8')
        CLIENT.unlink(missing_ok=True)
        fail('No s’ha pogut completar la instal·lació: ' + str(exc))

    print('Pas 34.2 instal·lat.')
    print('Ruta OpenAPI verificada:', route)
    print('Client TypeScript generat:', CLIENT)
    print('Panell actualitzat:', DASHBOARD)
    print('Còpia de seguretat:', BACKUP)


if __name__ == '__main__':
    install()
