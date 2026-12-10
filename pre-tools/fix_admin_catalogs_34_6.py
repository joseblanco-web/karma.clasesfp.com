"""Agrupa conductas y niveles en la sección catalogs de RoleDashboard.tsx y regenera la configuración de los catálogos."""
from __future__ import annotations

import json
import re
import runpy
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DASH = ROOT / 'frontend/src/components/RoleDashboard.tsx'
COMPONENT = ROOT / 'frontend/src/components/AdminCatalogs.tsx'
CONFIG = ROOT / 'frontend/src/api/adminCatalogConfig.ts'
OPENAPI = ROOT / 'backend/openapi.json'
ORIGINAL_INSTALLER = ROOT / 'tools/install_admin_catalogs.py'
BACKUP = DASH.with_name('RoleDashboard.tsx.pas34_5.bak')

IMPORT = "import AdminCatalogs from './AdminCatalogs'"
ROUTE = (
    "          ) : user.role === 'ADMINISTRATOR' && section === 'catalogs' ? (\n"
    '            <AdminCatalogs initialTab="behaviors" />\n'
)
BEFORE = "          ) : user.role === 'ADMINISTRATOR' && section === 'movements' ? ("


def fail(message: str) -> None:
    raise SystemExit('PAS 34.6 CORRECCIÓ — ERROR: ' + message)


def one_regex(src: str, pattern: str, description: str) -> re.Match[str]:
    found = list(re.finditer(pattern, src, flags=re.MULTILINE))
    if len(found) != 1:
        fail(
            f'No puc localitzar amb seguretat {description} (coincidències: {len(found)}). '
            'No s’ha modificat cap fitxer. Envia el bloc SectionId i la llista de navegació de RoleDashboard.tsx.'
        )
    return found[0]


def integrate_dashboard(src: str) -> str:
    if IMPORT not in src:
        anchor = "import AdminAcademic from './AdminAcademic'"
        if src.count(anchor) != 1:
            fail('Falta la importació del pas 34.4 a RoleDashboard.tsx. No es modifica res.')
        src = src.replace(anchor, anchor + '\n' + IMPORT, 1)

    if "section === 'catalogs'" not in src:
        if src.count(BEFORE) != 1:
            fail('La cadena de renderització del pas 34.1 no és única. No es modifica res.')
        src = src.replace(BEFORE, ROUTE + BEFORE, 1)
    elif ROUTE not in src:
        fail('Ja existix una ruta catalogs diferent; preferisc no sobreescriure-la.')

    if not re.search(r"\bid:\s*'catalogs'\s*,", src):
        anchor = one_regex(
            src,
            r"^(?P<indent>[ \t]*)\{[ \t]*id:\s*'audit'\s*,[^\n]*\},?[ \t]*$",
            "l'entrada de menú 'audit'",
        )
        indent = anchor.group('indent')
        line = anchor.group(0)
        entry = (
            f"{indent}{{ id: 'catalogs', title: 'Catàlegs', "
            "description: 'Conductes i nivells de Karma.' },"
        )
        src = src[:anchor.end()] + '\n' + entry + src[anchor.end():]

    # La unión de tipos del menú también debe admitir catalogs.
    if not re.search(r"(?m)^\s*\|\s*'catalogs'\s*$", src):
        anchor = one_regex(
            src,
            r"^(?P<indent>[ \t]*)\|\s*'audit'[ \t]*$",
            "l'entrada 'audit' de SectionId",
        )
        src = src[:anchor.end()] + "\n" + anchor.group('indent') + "| 'catalogs'" + src[anchor.end():]

    if src.count(IMPORT) != 1 or src.count(ROUTE) != 1 or len(re.findall(r"\bid:\s*'catalogs'\s*,", src)) != 1:
        fail('Les comprovacions de la integració no han passat. No es modifica res.')
    return src


def diagnosed_patch(spec: dict) -> None:
    path = '/api/admin/behaviors/{behavior_id}'
    op = spec.get('paths', {}).get(path, {}).get('patch')
    if not isinstance(op, dict):
        return
    from_schema = op.get('requestBody', {}).get('content', {}).get('application/json', {}).get('schema', {})
    if not isinstance(from_schema, dict):
        return
    ref = from_schema.get('$ref')
    if isinstance(ref, str) and ref.startswith('#/components/schemas/'):
        schema = spec.get('components', {}).get('schemas', {}).get(ref.split('/')[-1], {})
    else:
        schema = from_schema
    if not isinstance(schema, dict):
        return
    required = schema.get('required', [])
    if isinstance(required, list):
        print('  Diagnòstic PATCH conductes — camps obligatoris:', ', '.join(required) or '(cap)')
        print('  Camps declarats:', ', '.join(schema.get('properties', {})) or '(cap)')
    print('  Si PATCH no queda habilitat, no significa que el catàleg de lectura o l’alta estiguen malament.')


def main() -> None:
    for required in (DASH, COMPONENT, CONFIG, ORIGINAL_INSTALLER, OPENAPI):
        if not required.is_file():
            fail(f'Falta {required.relative_to(ROOT)}. Descomprimix el ZIP 34.6 i exporta OpenAPI.')
    try:
        spec = json.loads(OPENAPI.read_text(encoding='utf-8'))
    except (ValueError, OSError) as exc:
        fail(f'OpenAPI no es pot llegir: {exc}')
    if not isinstance(spec, dict) or not isinstance(spec.get('paths'), dict):
        fail('OpenAPI sense paths vàlids.')

    # La detección de rutas y campos se delega en el instalador de catálogos.
    helpers = runpy.run_path(str(ORIGINAL_INSTALLER), run_name='_karma_catalog_helpers_')
    catalog = {key: helpers['choose'](spec, key) for key in ('behaviors', 'levels')}
    output = helpers['generated_content'](catalog)
    original = DASH.read_text(encoding='utf-8')
    modified = integrate_dashboard(original)

    # La primera copia conserva el panel previo al parche.
    if modified != original and BACKUP.exists():
        fail(f'La còpia {BACKUP.name} ja existix. No la sobreescriuré.')
    if modified != original:
        BACKUP.write_text(original, encoding='utf-8')
    CONFIG.write_text(output, encoding='utf-8')
    if modified != original:
        DASH.write_text(modified, encoding='utf-8')

    print('PAS 34.6 — CORREGIT. Menú: Catàlegs → pestanyes Conductes i Nivells.')
    for key, entry in catalog.items():
        print(f"  {entry['title']}: GET {entry.get('listPath') or 'NO DISPONIBLE'}; alta: {bool(entry.get('create'))}; edició: {bool(entry.get('edit'))}; activar/desactivar: {entry.get('canSetActive', False)}")
    if modified != original:
        print('  Còpia de seguretat:', BACKUP.name)
    else:
        print('  Panell ja integrat: navegació sense canvis.')
    diagnosed_patch(spec)


if __name__ == '__main__':
    main()
