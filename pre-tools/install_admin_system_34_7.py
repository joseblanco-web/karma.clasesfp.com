"""Genera adminSystemConfig.ts a partir de OpenAPI y actualiza la navegación administrativa para mostrar la configuración del sistema."""
from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPEC = ROOT / 'backend/openapi.json'
DASH = ROOT / 'frontend/src/components/RoleDashboard.tsx'
CONFIG = ROOT / 'frontend/src/api/adminSystemConfig.ts'
COMPONENT = ROOT / 'frontend/src/components/AdminSystem.tsx'
BACKUP = DASH.with_name('RoleDashboard.tsx.pas34_7_before_fix.bak')

SETTINGS_GET = ('/api/admin/system-settings', '/api/admin/settings', '/api/admin/system-settings/current')
BACKUP_GET = ('/api/admin/backup', '/api/admin/backups/download', '/api/admin/backup/download')
ALLOWED = {'current_academic_year', 'initial_karma', 'ranking_mode'}
ROUTE_ANCHOR = "          ) : user.role === 'ADMINISTRATOR' && section === 'movements' ? ("
ROUTE = (
    "          ) : user.role === 'ADMINISTRATOR' && section === 'settings' ? (\n"
    '            <AdminSystem />\n'
)
IMPORT = "import AdminSystem from './AdminSystem'"


def fail(detail: str) -> None:
    raise SystemExit('PAS 34.7 — ERROR: ' + detail)


def resolve(spec: dict, raw: dict, depth: int = 0) -> dict:
    if not isinstance(raw, dict) or depth > 10:
        raise ValueError('Esquema desconegut.')
    if '$ref' in raw:
        prefix = '#/components/schemas/'
        ref = raw['$ref']
        if not isinstance(ref, str) or not ref.startswith(prefix):
            raise ValueError('Referència no local.')
        name = ref[len(prefix):]
        schema = spec.get('components', {}).get('schemas', {}).get(name)
        return resolve(spec, schema, depth + 1)
    if 'allOf' in raw:
        root = {'type': 'object', 'properties': {}, 'required': []}
        for child in raw['allOf']:
            part = resolve(spec, child, depth + 1)
            if part.get('type') != 'object':
                raise ValueError('allOf no és un objecte.')
            root['properties'].update(part.get('properties', {}))
            root['required'].extend(part.get('required', []))
        return root
    return raw


def compatible_operation(spec: dict, path: str, method: str) -> dict | None:
    data = spec.get('paths', {}).get(path)
    if not isinstance(data, dict):
        return None
    operation = data.get(method)
    if not isinstance(operation, dict):
        return None
    parameters = data.get('parameters', []) + operation.get('parameters', [])
    if any(isinstance(item, dict) and item.get('required') for item in parameters):
        return None
    return operation


def body_contract(spec: dict, operation: dict) -> dict | None:
    body = operation.get('requestBody')
    if not isinstance(body, dict):
        return None
    schema = body.get('content', {}).get('application/json', {}).get('schema')
    if not isinstance(schema, dict):
        return None
    try:
        resolved = resolve(spec, schema)
    except ValueError:
        return None
    props = resolved.get('properties')
    required = resolved.get('required', [])
    if not isinstance(props, dict) or not isinstance(required, list):
        return None
    if not (set(required) <= ALLOWED and {'initial_karma', 'ranking_mode'} <= props.keys()):
        return None
    if not (set(props.keys()) <= ALLOWED):
        # Los campos opcionales desconocidos también pueden cambiar el significado de una petición.
        return None
    if any(not isinstance(name, str) for name in required):
        return None
    return {'required': required, 'fields': list(props)}


def discover(spec: dict) -> dict:
    selected = next((path for path in SETTINGS_GET if compatible_operation(spec, path, 'get')), None)
    edit = None
    if selected:
        # El cambio de curso tiene un procedimiento propio.
        for method in ('patch', 'put'):
            operation = compatible_operation(spec, selected, method)
            if operation:
                contract = body_contract(spec, operation)
                if contract:
                    edit = {'path': selected, 'method': method.upper(), **contract}
                    break
    backup = None
    for path in BACKUP_GET:
        operation = compatible_operation(spec, path, 'get')
        if operation is None:
            continue
        content = operation.get('responses', {}).get('200', {}).get('content', {})
        if isinstance(content, dict) and any(
            kind.startswith(('application/octet-stream', 'application/zip', 'application/x-sqlite3', 'application/vnd.sqlite3'))
            for kind in content
        ):
            backup = path
            break
    return {'settingsPath': selected, 'update': edit, 'backupPath': backup}


def generate_config(details: dict) -> str:
    return (
        '/** Generat amb tools/install_admin_system_34_7.py des de backend/openapi.json. */\n'
        "export type SettingsUpdate = { path: string; method: 'PATCH' | 'PUT'; required: string[]; fields: string[] }\n"
        'export type AdminSystemConfig = { settingsPath: string | null; update: SettingsUpdate | null; backupPath: string | null }\n'
        'export const adminSystemConfig: AdminSystemConfig = '
        + json.dumps(details, ensure_ascii=False, indent=2) + '\n'
    )


def one_match(pattern: str, text: str, label: str) -> re.Match[str]:
    matches = list(re.finditer(pattern, text, flags=re.MULTILINE | re.DOTALL))
    if len(matches) != 1:
        fail(f'No reconec {label} (coincidències: {len(matches)}). No he modificat cap fitxer.')
    return matches[0]


def patch_dashboard(current: str) -> tuple[str, list[str]]:
    """Actualiza el menú administrativo cuando reconoce su declaración en el panel."""
    notes: list[str] = []
    if "section === 'catalogs'" not in current or 'AdminCatalogs' not in current:
        fail('Falta la integració funcional de Catàlegs del pas 34.6.')

    found = one_match(
        r"(?P<head>^[ \t]*const[ \t]+(?:ADMIN_ITEMS|adminItems|adminSections|administratorSections)"
        r"[^\n=]*=[ \t]*\[[ \t]*\n)"
        r"(?P<entries>.*?)"
        r"(?P<tail>^[ \t]*\][ \t]*;?[ \t]*$)",
        current, 'l’array de navegació de l’administrador',
    )
    head, entries, tail = found.group('head', 'entries', 'tail')
    lines = entries.splitlines(keepends=True)

    # La sustitución se limita a la lista de navegación administrativa.
    deleted: list[str] = []
    remaining: list[str] = []
    for line in lines:
        parsed = re.fullmatch(
            r"[ \t]*\{[ \t]*id:[ \t]*'(?P<id>[^']+)'[ \t]*,"
            r"[ \t]*title:[ \t]*'(?P<title>[^']+)'[^\r\n]*\},?[ \t]*(?:\r?\n)?",
            line,
        )
        if parsed and parsed.group('id') in {'behaviors', 'levels'}:
            deleted.append(parsed.group('title'))
        else:
            remaining.append(line)
    lines = remaining
    notes.append('Accessos antics retirats: ' + (', '.join(deleted) if deleted else '(ja retirats)'))

    catalogs = [i for i, line in enumerate(lines)
                if re.search(r"\{[ \t]*id:[ \t]*'catalogs'[ \t]*,", line)]
    settings = [i for i, line in enumerate(lines)
                if re.search(r"\{[ \t]*id:[ \t]*'settings'[ \t]*,", line)]
    if len(catalogs) != 1 or len(settings) > 1:
        fail('La navegació no conté un Catàlegs únic, o Configuració està duplicada.')
    if not settings:
        catalog_line = lines[catalogs[0]]
        indentation = re.match(r'^[ \t]*', catalog_line).group(0)
        newline = '\r\n' if '\r\n' in catalog_line else '\n'
        lines.insert(
            catalogs[0] + 1,
            indentation + "{ id: 'settings', title: 'Configuració', "
            "description: 'Opcions globals i còpies de seguretat.' }," + newline,
        )
        notes.append('S’ha afegit Configuració al menú.')

    current = current[:found.start()] + head + ''.join(lines) + tail + current[found.end():]

    if IMPORT not in current:
        anchor = "import AdminCatalogs from './AdminCatalogs'"
        if current.count(anchor) != 1:
            fail('No reconec la zona d’importacions del panell.')
        current = current.replace(anchor, anchor + '\n' + IMPORT, 1)
    if ROUTE not in current:
        if current.count(ROUTE_ANCHOR) != 1:
            fail('No reconec el punt d’inserció per a Configuració.')
        current = current.replace(ROUTE_ANCHOR, ROUTE + ROUTE_ANCHOR, 1)

    if not re.search(r"(?m)^[ \t]*\|[ \t]*'settings'[ \t]*$", current):
        positions = list(re.finditer(r"(?m)^(?P<indent>[ \t]*)\|[ \t]*'audit'[ \t]*$", current))
        if len(positions) != 1:
            fail('No reconec el tipus SectionId. No es modifica res.')
        anchor = positions[0]
        current = (current[:anchor.end()] + '\n' + anchor.group('indent')
                   + "| 'settings'" + current[anchor.end():])

    if current.count(IMPORT) != 1 or current.count(ROUTE) != 1:
        fail('La integració ha produït duplicats. No es modifica res.')
    if len(re.findall(r"\{[ \t]*id:[ \t]*'settings'[ \t]*,", current)) != 1:
        fail('Hi ha més d’una entrada Configuració. No es modifica res.')
    notes.append('Configuració general connectada a la navegació.')
    return current, notes


def main() -> None:
    for file in (SPEC, DASH, COMPONENT, CONFIG):
        if not file.is_file():
            fail(f'Falta {file.relative_to(ROOT)}. Revisa la instal·lació i exporta OpenAPI.')
    try:
        spec = json.loads(SPEC.read_text(encoding='utf-8'))
    except (ValueError, OSError) as cause:
        fail('No es pot llegir OpenAPI: ' + str(cause))
    if not isinstance(spec, dict) or not isinstance(spec.get('paths'), dict):
        fail('OpenAPI no conté paths vàlids.')

    details = discover(spec)
    before = DASH.read_text(encoding='utf-8')
    after, notes = patch_dashboard(before)
    updated_config = generate_config(details)
    previous_config = CONFIG.read_text(encoding='utf-8')
    if after != before and BACKUP.exists():
        fail(f'Ja existix la còpia {BACKUP.name}. No sobreescric còpies anteriors.')
    if after != before:
        BACKUP.write_text(before, encoding='utf-8')
    if updated_config != previous_config:
        CONFIG.write_text(updated_config, encoding='utf-8')
    if after != before:
        DASH.write_text(after, encoding='utf-8')
    print('PAS 34.7 — Instal·lació finalitzada')
    for item in notes: print(' ', item)
    print('  Consulta configuració:', details['settingsPath'] or 'No detectada')
    print('  Edició de preferències:', details['update']['method'] if details['update'] else 'No disponible')
    print('  Descàrrega de còpia:', details['backupPath'] or 'No detectada')
    if after != before: print('  Còpia de RoleDashboard:', BACKUP.name)
    else: print('  Navegació ja integrada: cap canvi.')


if __name__ == '__main__':
    main()
