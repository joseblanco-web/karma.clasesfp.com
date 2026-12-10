"""Genera adminAcademicConfig.ts con las rutas y campos de grupos, alumnado, matrículas y asignaciones docentes. Integra la vista en el panel."""
from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPEC = ROOT / 'backend/openapi.json'
DASH = ROOT / 'frontend/src/components/RoleDashboard.tsx'
DEST = ROOT / 'frontend/src/api/adminAcademicConfig.ts'
TEMPLATE = ROOT / 'tools/admin_academic_config_base.ts.txt'
COMPONENT = ROOT / 'frontend/src/components/AdminAcademic.tsx'

RESOURCES = {
    'groups': ('Grups', ('groups',), {
        'name': 'Nom del grup', 'academic_year': 'Curs acadèmic'}),
    'students': ('Alumnat', ('students',), {
        'first_name': 'Nom', 'last_name': 'Cognoms', 'nia': 'NIA',
        'user_id': 'Compte associat'}),
    'enrollments': ('Matrícules', ('enrollments',), {
        'student_id': 'Alumne/a', 'group_id': 'Grup', 'alias': 'Àlies',
        'initial_karma': 'Karma inicial', 'is_active': 'Matrícula activa'}),
    'assignments': ('Assignacions docents', ('teaching-assignments', 'teaching_assignments'), {
        'teacher_user_id': 'Professor/a', 'group_id': 'Grup',
        'is_active': 'Assignació activa'}),
}


def fail(message: str):
    raise SystemExit('ERROR PAS 34.4: ' + message)


def resolve(schema, spec, depth=0):
    if not isinstance(schema, dict) or depth > 12:
        raise ValueError('Esquema desconegut.')
    if '$ref' in schema:
        ref = schema['$ref']
        prefix = '#/components/schemas/'
        if not isinstance(ref, str) or not ref.startswith(prefix):
            raise ValueError('Referència d’esquema desconeguda.')
        name = ref[len(prefix):].replace('~1', '/').replace('~0', '~')
        source = spec.get('components', {}).get('schemas', {}).get(name)
        return resolve(source, spec, depth+1)
    if 'allOf' in schema:
        merged = {'type': 'object', 'properties': {}, 'required': []}
        for sub in schema['allOf']:
            value = resolve(sub, spec, depth+1)
            if value.get('type') != 'object':
                raise ValueError('Combinació de camps desconeguda.')
            merged['properties'].update(value.get('properties', {}))
            merged['required'].extend(value.get('required', []))
        return merged
    for field in ('anyOf', 'oneOf'):
        if field in schema:
            members = [resolve(v, spec, depth+1) for v in schema[field]]
            valid = [v for v in members if v.get('type') != 'null']
            if len(valid) != 1:
                raise ValueError('Unió de camps desconeguda.')
            return {**valid[0], 'nullable': len(members) > 1}
    return schema


def body_fields(op, spec, allowed):
    body = op.get('requestBody')
    if not isinstance(body, dict):
        raise ValueError('Falta un cos JSON declarat.')
    if '$ref' in body:
        prefix = '#/components/requestBodies/'
        ref = body['$ref']
        if not isinstance(ref, str) or not ref.startswith(prefix):
            raise ValueError('requestBody no local.')
        body = spec.get('components', {}).get('requestBodies', {}).get(ref[len(prefix):])
    if not isinstance(body, dict):
        raise ValueError('requestBody no reconegut.')
    json_part = body.get('content', {}).get('application/json')
    if not isinstance(json_part, dict) or 'schema' not in json_part:
        raise ValueError('No existeix esquema application/json.')
    root = resolve(json_part['schema'], spec)
    if root.get('type') != 'object' or not isinstance(root.get('properties'), dict):
        raise ValueError('El cos no és un objecte amb camps.')
    props = root['properties']
    required = root.get('required', [])
    if not isinstance(required, list) or any(x not in allowed for x in required):
        raise ValueError('Conté camps obligatoris no preparats.')
    fields = []
    for name, description in allowed.items():
        if name not in props:
            continue
        schema = resolve(props[name], spec)
        dtype = schema.get('type')
        if dtype == 'boolean':
            kind = 'boolean'
        elif dtype == 'integer':
            kind = 'number'
        elif dtype == 'string':
            kind = 'select' if isinstance(schema.get('enum'), list) else 'text'
        else:
            if name in required: raise ValueError('Tipus no admés en ' + name)
            continue
        field = {'name': name, 'label': description, 'kind': kind, 'required': name in required}
        for key in ('minLength', 'maxLength', 'minimum', 'maximum', 'pattern'):
            value = schema.get(key)
            if key in ('minLength', 'maxLength') and type(value) is int and 0 <= value <= 10000:
                field[key] = value
            elif key in ('minimum', 'maximum') and type(value) in (int, float):
                field[key] = value
            elif key == 'pattern' and isinstance(value, str) and len(value) < 300:
                field[key] = value
        if isinstance(schema.get('enum'), list):
            if not all(isinstance(x, str) for x in schema['enum']):
                raise ValueError('Enum desconeguda en ' + name)
            field['options'] = schema['enum']
        if schema.get('nullable') or schema.get('type') == ['string', 'null']:
            field['nullable'] = True
        fields.append(field)
    if any(name not in {f['name'] for f in fields} for name in required):
        raise ValueError('No estan representats tots els obligatoris.')
    return fields, required


def get_route(spec, candidates, method):
    for suffix in candidates:
        path = '/api/admin/' + suffix
        op = spec['paths'].get(path, {}).get(method.lower())
        if isinstance(op, dict) and any(str(k).startswith('2') for k in op.get('responses', {})):
            if method == 'GET':
                args = spec['paths'].get(path, {}).get('parameters', []) + op.get('parameters', [])
                if any(p.get('required') and p.get('in') in ('query','header') for p in args if isinstance(p,dict)):
                    continue
            return path, op
    return None, None


def action_for(spec, base, method, allowed, detail=False):
    path = base
    if detail:
        found = [x for x in spec['paths'] if re.fullmatch(re.escape(base) + r'/\{[a-zA-Z_][a-zA-Z_0-9]*\}', x)]
        path = found[0] if len(found) == 1 else None
    if not path:
        return None
    op = spec['paths'].get(path, {}).get(method.lower())
    if not isinstance(op, dict) or not any(str(k).startswith('2') for k in op.get('responses', {})):
        return None
    try:
        fields, required = body_fields(op, spec, allowed)
    except ValueError as exc:
        print('  NO HABILITAT:', method, path, '-', exc)
        return None
    if not fields:
        print('  NO HABILITAT:', method, path, '- no hi ha camps editables reconeguts.')
        return None
    return {'method': method, 'path': path, 'fields': fields, 'required': required}


def generate_config():
    if not SPEC.exists(): fail('Falta backend/openapi.json. Executa export_openapi primer.')
    try: spec = json.loads(SPEC.read_text(encoding='utf-8'))
    except (OSError, ValueError) as exc: fail('OpenAPI no es pot llegir: ' + str(exc))
    if not isinstance(spec, dict) or not isinstance(spec.get('paths'), dict):
        fail('OpenAPI invàlid: paths absent.')
    configs = {}
    for key, (name, suffixes, fields) in RESOURCES.items():
        base, _ = get_route(spec, suffixes, 'GET')
        item = {'name': name, 'listPath': base}
        if base:
            item['create'] = action_for(spec, base, 'POST', fields) or None
            item['edit'] = (action_for(spec, base, 'PATCH', fields, True)
                            or action_for(spec, base, 'PUT', fields, True))
            item['canSetActive'] = bool(
                item['edit'] and not item['edit']['required'] and item['edit']['method'] == 'PATCH'
                and 'is_active' in {f['name'] for f in item['edit']['fields']}
            )
        else:
            item['canSetActive'] = False
        # Una entidad puede carecer de listPath. Las operaciones opcionales se omiten cuando faltan.
        configs[key] = {k:v for k,v in item.items() if v is not None or k == 'listPath'}
        print(f'  {name}: GET {base or "(no disponible)"} | alta: {"sí" if item.get("create") else "no"} | edició: {"sí" if item.get("edit") else "no"}')
    if not TEMPLATE.exists() or not COMPONENT.exists():
        fail('Falten fitxers del paquet 34.4. Descomprimix-lo en l’arrel.')
    raw = TEMPLATE.read_text(encoding='utf-8')
    marker = '/*__ACADEMIC_CONFIG__*/'
    if raw.count(marker) != 1: fail('Plantilla incorrecta.')
    return raw.replace(marker, json.dumps(configs, ensure_ascii=False, indent=2))


def main():
    content = generate_config()
    if not DASH.exists(): fail('No existix RoleDashboard.tsx.')
    original = DASH.read_text(encoding='utf-8')
    import_line = "import AdminAcademic from './AdminAcademic'"
    anchor_import = "import AdminUsers from './AdminUsers'"
    anchor_render = "          ) : user.role === 'ADMINISTRATOR' && section === 'movements' ? ("
    route_render = "          ) : user.role === 'ADMINISTRATOR' && (section === 'admin-groups' || section === 'students') ? (\n            <AdminAcademic initialTab={section === 'admin-groups' ? 'groups' : 'students'} />\n"
    if import_line in original:
        if route_render.strip() not in original:
            fail('La importació existix però la ruta no està integrada; no modifique res.')
        print('Panell acadèmic ja integrat; regeneració només de configuració.')
        updated = original
    else:
        for token in (anchor_import, anchor_render):
            if original.count(token) != 1: fail('RoleDashboard diferix de l’esperat (' + token + '); no he modificat res.')
        updated = original.replace(anchor_import, anchor_import + '\n' + import_line, 1)
        updated = updated.replace(anchor_render, route_render + anchor_render, 1)
    if updated != original:
        backup = DASH.with_name('RoleDashboard.tsx.pas34_3.bak')
        if backup.exists(): fail('Ja existix ' + str(backup) + '. Comprova una instal·lació anterior.')
        backup.write_text(original, encoding='utf-8')
    DEST.write_text(content, encoding='utf-8')
    if updated != original: DASH.write_text(updated, encoding='utf-8')
    print('Pas 34.4 preparat. Configuració:', DEST)
    if updated != original: print('Panell integrat amb còpia:', backup)


if __name__ == '__main__':
    main()
