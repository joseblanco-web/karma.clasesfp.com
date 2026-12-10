"""Genera las acciones de alta, edición, activación y restablecimiento de contraseñas que admite el contrato de usuarios."""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPEC = ROOT / 'backend/openapi.json'
DEST = ROOT / 'frontend/src/api/adminUserActions.ts'
DASHBOARD = ROOT / 'frontend/src/components/RoleDashboard.tsx'
SOURCE = ROOT / 'tools/admin_user_actions_base.ts.txt'

FIELDS = {
    'email': ('Correu electrònic', 'email'),
    'first_name': ('Nom', 'text'),
    'last_name': ('Cognoms', 'text'),
    'role': ('Rol', 'select'),
    'is_active': ('Compte actiu', 'boolean'),
    'must_change_password': ('Obligar a canviar la contrasenya', 'boolean'),
    'password': ('Contrasenya inicial', 'password'),
    'new_password': ('Contrasenya nova', 'password'),
    'temporary_password': ('Contrasenya temporal', 'password'),
    'confirm_password': ('Confirma la contrasenya', 'password'),
}


def fail(text: str) -> None:
    raise SystemExit('ERROR PAS 34.3: ' + text)


def load_openapi():
    if not SPEC.is_file():
        fail('Falta backend/openapi.json. Executa l’exportació OpenAPI del backend.')
    try:
        spec = json.loads(SPEC.read_text(encoding='utf-8'))
    except (ValueError, OSError) as exc:
        fail(f'No es pot llegir l’OpenAPI: {exc}')
    if not isinstance(spec, dict) or not isinstance(spec.get('paths'), dict):
        fail('El contracte OpenAPI no és vàlid.')
    return spec


def resolve(schema, spec, depth=0):
    if not isinstance(schema, dict) or depth > 10:
        raise ValueError('Esquema no reconegut o massa profund.')
    if '$ref' in schema:
        ref = schema['$ref']
        prefix = '#/components/schemas/'
        if not isinstance(ref, str) or not ref.startswith(prefix):
            raise ValueError('Referència d’esquema no local.')
        name = ref[len(prefix):].replace('~1', '/').replace('~0', '~')
        source = spec.get('components', {}).get('schemas', {}).get(name)
        if not isinstance(source, dict):
            raise ValueError('Esquema no trobat: ' + name)
        return resolve(source, spec, depth+1)
    if 'allOf' in schema:
        parts = [resolve(sub, spec, depth+1) for sub in schema['allOf']]
        merged = {'type': 'object', 'properties': {}, 'required': []}
        for part in parts:
            merged['properties'].update(part.get('properties', {}))
            merged['required'].extend(part.get('required', []))
        return merged
    if 'anyOf' in schema or 'oneOf' in schema:
        alternatives = schema.get('anyOf', schema.get('oneOf'))
        usable = []
        for value in alternatives:
            part = resolve(value, spec, depth+1)
            if part.get('type') != 'null':
                usable.append(part)
        if len(usable) != 1:
            raise ValueError('Unió de tipus no representable de forma segura.')
        return usable[0]
    return schema


def field_specs(schema, spec):
    data = resolve(schema, spec)
    if data.get('type') != 'object' and not isinstance(data.get('properties'), dict):
        raise ValueError('El cos de la petició no és un objecte JSON.')
    properties = data.get('properties', {})
    required = data.get('required', [])
    if not isinstance(properties, dict) or not isinstance(required, list):
        raise ValueError('Propietats o obligatorietat no reconegudes.')
    if unknown := set(required) - set(FIELDS):
        raise ValueError('Camps obligatoris no preparats: ' + ', '.join(sorted(unknown)))

    output = []
    for name, source in properties.items():
        if name not in FIELDS:
            continue
        description, hint_kind = FIELDS[name]
        resolved = resolve(source, spec)
        data_type = resolved.get('type')
        if name == 'role' and isinstance(resolved.get('enum'), list):
            kind = 'select'
            options = resolved['enum']
        elif data_type == 'boolean':
            kind = 'boolean'
            options = None
        elif data_type == 'string':
            kind = hint_kind if hint_kind != 'select' else 'text'
            options = None
        else:
            if name in required:
                raise ValueError('Tipus no compatible en el camp ' + name)
            continue
        item = {'name': name, 'label': description, 'kind': kind, 'required': name in required}
        for field in ('minLength', 'maxLength'):
            v = resolved.get(field)
            if type(v) is int and 0 <= v <= 2048:
                item[field] = v
        if options is not None:
            if not all(isinstance(value, str) for value in options):
                raise ValueError('Enumeració no vàlida: ' + name)
            item['options'] = options
        output.append(item)

    if unknown := set(required) - {item['name'] for item in output}:
        raise ValueError('Falten camps obligatoris: ' + ', '.join(sorted(unknown)))
    return output, required


def operation(spec, path, method):
    entry = spec['paths'].get(path)
    if not isinstance(entry, dict):
        return None
    action = entry.get(method.lower())
    if not isinstance(action, dict):
        return None
    if not any(str(code).startswith('2') for code in action.get('responses', {})):
        return None
    return action


def json_body(action, spec):
    request = action.get('requestBody')
    if request is None:
        return [], [], False
    if '$ref' in request:
        ref = request['$ref']
        prefix = '#/components/requestBodies/'
        if not isinstance(ref, str) or not ref.startswith(prefix):
            raise ValueError('Referència de requestBody no admesa.')
        name = ref[len(prefix):]
        request = spec.get('components', {}).get('requestBodies', {}).get(name)
    if not isinstance(request, dict):
        raise ValueError('requestBody no reconegut.')
    content = request.get('content', {})
    if 'application/json' not in content:
        raise ValueError('El cos no admet application/json.')
    schema = content['application/json'].get('schema')
    if not schema:
        raise ValueError('Falta un esquema JSON de petició.')
    fields, required = field_specs(schema, spec)
    return fields, required, True


def find_route(spec, suffix, methods):
    # La coincidencia exacta evita incluir operaciones de otros recursos.
    if suffix == 'base':
        candidates = ['/api/admin/users']
    elif suffix == 'detail':
        candidates = [p for p in spec['paths'] if re.fullmatch(r'/api/admin/users/\{[A-Za-z_][A-Za-z0-9_]*\}', p)]
    else:
        candidates = [p for p in spec['paths'] if re.fullmatch(r'/api/admin/users/\{[A-Za-z_][A-Za-z0-9_]*\}/' + re.escape(suffix), p)]
    for method in methods:
        for path in candidates:
            action = operation(spec, path, method)
            if action:
                return path, method, action
    return None


def schema_action(spec, route):
    if route is None:
        return None
    path, method, action = route
    fields, required, body_required = json_body(action, spec)
    return {
        'method': method.upper(),
        'path': path,
        'fields': fields,
        'required': required,
        'bodyRequired': body_required,
    }


def generate():
    spec = load_openapi()
    if not operation(spec, '/api/admin/users', 'get'):
        fail('Cal GET /api/admin/users abans d’activar els formularis administratius.')
    if not SOURCE.is_file() or not DEST.parent.is_dir():
        fail('No s’han trobat els fitxers del paquet. Descomprimix el ZIP a ~/karma-fpgb.')

    actions = {}
    notes = []
    known_routes = {
        'create': find_route(spec, 'base', ['post']),
        'edit': find_route(spec, 'detail', ['patch', 'put']),
        'activate': find_route(spec, 'activate', ['post', 'patch']),
        'deactivate': find_route(spec, 'deactivate', ['post', 'patch']),
        'reset': find_route(spec, 'reset-password', ['post', 'patch']),
    }
    for name, route in known_routes.items():
        if route is None:
            notes.append(f'{name}: la ruta no existix; acció desactivada.')
            continue
        try:
            actions[name] = schema_action(spec, route)
        except ValueError as exc:
            notes.append(f'{name}: esquema no suportat ({exc}); acció desactivada.')

    # A falta de rutas específicas, se admite PATCH si permite enviar solo is_active.
    edit = actions.get('edit')
    if edit and edit['method'] == 'PATCH' and not edit['required']:
        editable = {field['name'] for field in edit['fields']}
        if 'is_active' in editable:
            for name, active in [('activate', True), ('deactivate', False)]:
                if name not in actions:
                    actions[name] = {
                        'method': edit['method'], 'path': edit['path'],
                        'fields': [], 'required': [], 'bodyRequired': True,
                        'fixed': {'is_active': active},
                    }
                    notes.append(f'{name}: operació sobre is_active via PATCH verificat.')

    # Algunas operaciones distinguen la ausencia de cuerpo de un objeto JSON vacío.
    if not actions:
        notes.append('Cap ruta administrativa d’escriptura compatible: es manté només consulta.')
    body = SOURCE.read_text(encoding='utf-8')
    if body.count('/*__GENERATED_ACTIONS__*/') != 1:
        fail('La plantilla del client no té el marcador esperat.')
    output = body.replace('/*__GENERATED_ACTIONS__*/', json.dumps(actions, ensure_ascii=False, indent=2))
    previous = DEST.read_text(encoding='utf-8') if DEST.exists() else None
    if previous != output:
        backup = DEST.with_name('adminUserActions.ts.pas34_2.bak')
        if previous is not None and previous != SOURCE.read_text(encoding='utf-8') and not backup.exists():
            backup.write_text(previous, encoding='utf-8')
        DEST.write_text(output, encoding='utf-8')
    print('PAS 34.3 — Contracte OpenAPI revisat:')
    for name, action in actions.items():
        print('  ACTIVA:', name, action['method'], action['path'], 'camps:', ', '.join(f['name'] for f in action['fields']) or '(sense camps)')
    for note in notes:
        print('  NOTA:', note)
    print('Client generat:', DEST)
    # El panel utiliza la cuenta actual para bloquear su propia desactivación.
    # FastAPI comprueba los permisos al recibir la petición.
    if DASHBOARD.is_file():
        current = DASHBOARD.read_text(encoding='utf-8')
        marker = '<AdminUsers />'
        replacement = '<AdminUsers currentUserId={user.id} />'
        if marker in current and current.count(marker) == 1:
            backup = DASHBOARD.with_name('RoleDashboard.tsx.pas34_2.bak')
            if backup.exists():
                print('AVÍS: existeix la còpia anterior; no es modifica RoleDashboard.')
            else:
                backup.write_text(current, encoding='utf-8')
                DASHBOARD.write_text(current.replace(marker, replacement), encoding='utf-8')
                print('Panell adaptat per a impedir autodesactivació a la interfície.')
        elif replacement not in current:
            print('AVÍS: RoleDashboard té un patró diferent; mantinc la versió existent.')
    print('No s’han modificat FastAPI ni SQLite.')


if __name__ == '__main__':
    generate()
