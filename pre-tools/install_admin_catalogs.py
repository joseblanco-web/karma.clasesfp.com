"""Genera adminCatalogConfig.ts con las operaciones de conductas y niveles e integra ambas vistas en la navegación."""
from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OPENAPI = ROOT / 'backend/openapi.json'
DASH = ROOT / 'frontend/src/components/RoleDashboard.tsx'
CONFIG = ROOT / 'frontend/src/api/adminCatalogConfig.ts'
COMPONENT = ROOT / 'frontend/src/components/AdminCatalogs.tsx'
BACKUP = DASH.with_name('RoleDashboard.tsx.pas34_5.bak')

FIELDS = {
    'behaviors': {
        'name': 'Conducta', 'type': 'Tipus', 'points': 'Punts', 'is_active': 'Activa',
    },
    'levels': {
        'name': 'Nivell', 'description': 'Descripció', 'min_points': 'Mínim (buit = sense límit)',
        'max_points': 'Màxim (buit = sense límit)', 'visual_indicator': 'Indicador visual',
        'privileges': 'Privilegis',
    },
}
CANDIDATES = {
    'behaviors': ('/api/admin/behaviors', '/api/admin/karma-behaviors', '/api/admin/karma_behaviors'),
    'levels': ('/api/admin/karma-levels', '/api/admin/levels', '/api/admin/karma_levels'),
}


def fail(message: str):
    raise SystemExit('PAS 34.6 — ERROR: ' + message)


def resolve(src, spec, depth=0):
    if not isinstance(src, dict) or depth > 12:
        raise ValueError('Esquema no reconegut.')
    if '$ref' in src:
        ref = src['$ref']
        prefix = '#/components/schemas/'
        if not isinstance(ref, str) or not ref.startswith(prefix):
            raise ValueError('Referència no local.')
        token = ref[len(prefix):].replace('~1', '/').replace('~0', '~')
        return resolve(spec.get('components', {}).get('schemas', {}).get(token), spec, depth+1)
    if 'allOf' in src:
        props, required = {}, []
        for sub in src['allOf']:
            data = resolve(sub, spec, depth + 1)
            if data.get('type') != 'object': raise ValueError('allOf no compatible.')
            props.update(data.get('properties', {}))
            required.extend(data.get('required', []))
        return {'type': 'object', 'properties': props, 'required': required}
    if 'anyOf' in src or 'oneOf' in src:
        branches = [resolve(x, spec, depth + 1) for x in src.get('anyOf', src.get('oneOf'))]
        nonnull = [x for x in branches if x.get('type') != 'null']
        if len(nonnull) != 1: raise ValueError('Unió no representable.')
        return {**nonnull[0], 'nullable': len(branches) > 1}
    if isinstance(src.get('type'), list):
        types = src['type']
        if len(types) == 2 and 'null' in types:
            return {**src, 'type': next(t for t in types if t != 'null'), 'nullable': True}
    return src


def fields_for(op, spec, entity):
    source = op.get('requestBody')
    if not isinstance(source, dict): raise ValueError('Falta requestBody.')
    if '$ref' in source:
        prefix = '#/components/requestBodies/'
        if not source['$ref'].startswith(prefix): raise ValueError('Referència externa de requestBody.')
        source = spec.get('components', {}).get('requestBodies', {}).get(source['$ref'][len(prefix):])
    if not isinstance(source, dict): raise ValueError('No es pot resoldre requestBody.')
    body = source.get('content', {}).get('application/json', {})
    if not isinstance(body, dict): raise ValueError('Falta JSON.')
    structure = resolve(body.get('schema'), spec)
    if structure.get('type') != 'object' or not isinstance(structure.get('properties'), dict):
        raise ValueError('Esquema JSON no compatible.')
    required = structure.get('required', [])
    if not isinstance(required, list) or any(field not in FIELDS[entity] for field in required):
        raise ValueError('Camps obligatoris desconeguts.')
    result = []
    for name, label in FIELDS[entity].items():
        if name not in structure['properties']: continue
        field = resolve(structure['properties'][name], spec)
        typ = field.get('type')
        kind = None
        if typ == 'boolean': kind = 'boolean'
        elif typ == 'integer': kind = 'number'
        elif typ == 'string':
            kind = 'select' if isinstance(field.get('enum'), list) else 'textarea' if name in ('description','privileges') else 'text'
        if kind is None:
            if name in required: raise ValueError(f'Tipus no admés en {name}.')
            continue
        item = {'name': name, 'label': label, 'kind': kind, 'required': name in required}
        if field.get('nullable') or typ is None and field.get('default') is None:
            if field.get('nullable'): item['nullable'] = True
        for attr in ('minLength', 'maxLength', 'minimum', 'maximum'):
            v = field.get(attr)
            if type(v) is int and 0 <= abs(v) <= 1000000: item[attr] = v
        if kind == 'select':
            if not all(isinstance(x, str) for x in field['enum']): raise ValueError('Enum no compatible.')
            item['options'] = field['enum']
        result.append(item)
    if set(required) - {x['name'] for x in result}:
        raise ValueError('Falten obligatoris reconeguts.')
    if not result: raise ValueError('No hi ha camps editables.')
    return result


def success(op):
    return isinstance(op, dict) and any(str(s).startswith('2') for s in op.get('responses', {}))


def action(spec, path, method, entity):
    op = spec['paths'].get(path, {}).get(method.lower())
    if not success(op): return None
    try: return {'path': path, 'method': method, 'fields': fields_for(op, spec, entity)}
    except ValueError as exc:
        print(f'  NO HABILITAT: {method} {path} ({exc})')
        return None


def choose(spec, entity):
    base = next((p for p in CANDIDATES[entity] if success(spec['paths'].get(p, {}).get('get'))), None)
    item = {'title': 'Conductes' if entity == 'behaviors' else 'Nivells de Karma', 'listPath': base}
    if not base: return item
    getop = spec['paths'][base]['get']
    args = spec['paths'][base].get('parameters', []) + getop.get('parameters', [])
    if any(isinstance(p, dict) and p.get('required') and p.get('in') in ('query','header') for p in args):
        print(f'  NO HABILITAT GET {base}: paràmetre addicional obligatori.')
        item['listPath'] = None
        return item
    item['create'] = action(spec, base, 'POST', entity)
    detail = [p for p in spec['paths'] if re.fullmatch(re.escape(base) + r'/\{[a-zA-Z_][a-zA-Z_0-9]*\}', p)]
    if len(detail) == 1:
        item['edit'] = action(spec, detail[0], 'PATCH', entity) or action(spec, detail[0], 'PUT', entity)
    edit = item.get('edit')
    item['canSetActive'] = bool(entity == 'behaviors' and edit and edit['method'] == 'PATCH'
        and any(f['name'] == 'is_active' for f in edit['fields'])
        and not any(f['required'] for f in edit['fields']))
    return item


def generated_content(catalogs):
    previous = CONFIG.read_text(encoding='utf-8')
    marker = 'export const adminCatalogs: Record<CatalogKey, CatalogEntity> = '
    if previous.count(marker) != 1: fail('Config de catàlegs no reconeguda.')
    return previous[:previous.index(marker) + len(marker)] + json.dumps(catalogs, indent=2, ensure_ascii=False) + '\n'


def main():
    if not OPENAPI.is_file(): fail('Falta backend/openapi.json (exporta OpenAPI primer).')
    if not COMPONENT.is_file() or not CONFIG.is_file() or not DASH.is_file():
        fail('Falten fitxers; descomprimix el ZIP a ~/karma-fpgb.')
    try: spec = json.loads(OPENAPI.read_text(encoding='utf-8'))
    except (ValueError, OSError) as exc: fail(f'No es pot llegir OpenAPI: {exc}')
    if not isinstance(spec, dict) or not isinstance(spec.get('paths'), dict): fail('OpenAPI invàlid.')
    catalogs = {entity: choose(spec, entity) for entity in ('behaviors','levels')}
    current = DASH.read_text(encoding='utf-8')
    import_line = "import AdminCatalogs from './AdminCatalogs'"
    # Las claves de navegación deben coincidir con las declaradas en el panel.
    injection = "          ) : user.role === 'ADMINISTRATOR' && (section === 'behaviors' || section === 'levels') ? (\n" \
                "            <AdminCatalogs initialTab={section === 'behaviors' ? 'behaviors' : 'levels'} />\n"
    marker = "          ) : user.role === 'ADMINISTRATOR' && section === 'movements' ? ("
    if import_line not in current:
        if current.count("import AdminAcademic from './AdminAcademic'") != 1 or current.count(marker) != 1:
            fail('RoleDashboard no té les marques esperades. No s’ha modificat res.')
        updated = current.replace("import AdminAcademic from './AdminAcademic'", "import AdminAcademic from './AdminAcademic'\n" + import_line, 1)
        updated = updated.replace(marker, injection + marker, 1)
        if not re.search(r"id:\s*'behaviors'", updated) or not re.search(r"id:\s*'levels'", updated):
            fail('No he trobat els ids de navegació behaviors / levels; cal revisar RoleDashboard.')
    else:
        if injection.strip() not in current:
            fail('Ja hi ha importació, però falta integració del contingut.')
        updated = current
    output = generated_content(catalogs)
    if updated != current:
        if BACKUP.exists(): fail('Ja hi ha una còpia de seguretat ' + str(BACKUP))
        BACKUP.write_text(current, encoding='utf-8')
    CONFIG.write_text(output, encoding='utf-8')
    if updated != current: DASH.write_text(updated, encoding='utf-8')
    print('PAS 34.6 — Catàlegs detectats:')
    for key, value in catalogs.items():
        print(f"  {value['title']}: consulta {value['listPath'] or 'NO DISPONIBLE'} | alta {bool(value.get('create'))} | edició {bool(value.get('edit'))} | activació {value.get('canSetActive', False)}")
    if updated != current: print('Panell integrat. Còpia de seguretat:', BACKUP)
    else: print('Panell ja integrat; configuració regenerada.')
    print('No s’ha modificat FastAPI ni SQLite.')


if __name__ == '__main__': main()
