"""Localiza las consultas personales de karma en OpenAPI, genera studentKarmaConfig.ts e incorpora StudentKarma al panel."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPEC = ROOT / 'backend/openapi.json'
DASH = ROOT / 'frontend/src/components/RoleDashboard.tsx'
CONFIG = ROOT / 'frontend/src/api/studentKarmaConfig.ts'
COMPONENT = ROOT / 'frontend/src/components/StudentKarma.tsx'
BACKUP = DASH.with_name('RoleDashboard.tsx.pas36_pre_portal.bak')

SUMMARY = (
    '/api/student/me/karma-summary',
    '/api/student/me/karma',
    '/api/student/karma-summary',
    '/api/student/my-karma',
    '/api/student/karma',
    '/api/student/dashboard',
    '/api/student/me',
)
HISTORY = (
    '/api/student/me/karma-transactions',
    '/api/student/karma-transactions',
    '/api/student/me/transactions',
    '/api/student/transactions',
    '/api/student/my-transactions',
    '/api/student/karma-history',
)


def fail(reason: str) -> None:
    raise SystemExit('PAS 36 — ERROR: ' + reason)


def discover(spec: dict, candidates: tuple[str, ...]) -> str | None:
    for path in candidates:
        item = spec.get('paths', {}).get(path)
        if not isinstance(item, dict) or not isinstance(item.get('get'), dict):
            continue
        operation = item['get']
        params = item.get('parameters', []) + operation.get('parameters', [])
        # Las consultas personales deben poder resolverse sin un identificador proporcionado por el cliente.
        if '{' in path or '}' in path or any(p.get('required') for p in params if isinstance(p, dict)):
            continue
        return path
    return None


def patch_dashboard(current: str) -> str:
    import_line = "import StudentKarma from './StudentKarma'"
    branch = (
        "          ) : user.role === 'STUDENT' && section === 'my-karma' ? (\n"
        "            <StudentKarma />\n"
    )
    if "| 'my-karma'" not in current or "id: 'my-karma'" not in current:
        fail('No trobe la secció de l’estudiant en RoleDashboard.tsx.')
    if branch in current and import_line in current:
        return current
    if "section === 'my-karma' ?" in current:
        fail('Ja hi ha una implementació de my-karma que no reconec. No la sobreescric.')
    anchor_import = "import type { AuthUser } from '../api/auth'"
    if import_line not in current:
        if current.count(anchor_import) != 1:
            fail('No reconec les importacions de RoleDashboard.')
        current = current.replace(anchor_import, import_line + '\n' + anchor_import, 1)
    if "user.role === 'STUDENT' && section === 'home' ?" not in current:
        home_anchor = "          ) : section === 'home' ? ("
        if current.count(home_anchor) != 1:
            fail('No reconec el punt d’inserció del panell inicial.')
        current = current.replace(home_anchor,
            "          ) : user.role === 'STUDENT' && section === 'home' ? (\n"
            "            <StudentKarma compact />\n"
            + home_anchor, 1)
    fallback = '          ) : (\n            <section className="placeholder-panel">'
    if branch not in current:
        if current.count(fallback) != 1:
            fail('No reconec el punt final de les rutes en RoleDashboard; no faig canvis.')
        current = current.replace(fallback, branch + fallback, 1)
    if current.count(import_line) != 1 or current.count(branch) != 1:
        fail('Integració duplicada.')
    return current


def main() -> None:
    for file in (SPEC, DASH, CONFIG, COMPONENT):
        if not file.is_file():
            fail(f'Falta {file.relative_to(ROOT)}.')
    try:
        spec = json.loads(SPEC.read_text(encoding='utf-8'))
    except (OSError, ValueError) as exc:
        fail(f'OpenAPI no vàlid: {exc}')
    if not isinstance(spec, dict) or not isinstance(spec.get('paths'), dict):
        fail('OpenAPI no conté paths.')
    summary = discover(spec, SUMMARY)
    history = discover(spec, HISTORY)
    config = (
        '/** Fitxer generat des del backend/openapi.json pel pas 36. */\n'
        'export const studentKarmaConfig: { summaryPath: string | null; historyPath: string | null } = '
        + json.dumps({'summaryPath': summary, 'historyPath': history}, indent=2) + '\n'
    )
    before = DASH.read_text(encoding='utf-8')
    after = patch_dashboard(before)
    if after != before and BACKUP.exists():
        fail(f'Ja existix {BACKUP.name}. Per seguretat no la sobreescric.')
    if after != before:
        BACKUP.write_text(before, encoding='utf-8')
    CONFIG.write_text(config, encoding='utf-8')
    if after != before:
        DASH.write_text(after, encoding='utf-8')
    print('PAS 36 — Instal·lació correcta.')
    print('  Consulta de Karma propi:', summary or 'NO DETECTADA')
    print('  Historial propi:', history or 'NO DETECTAT')
    print('  Rol STUDENT → El meu Karma:', 'Integrat' if after != before else 'Ja estava integrat')
    if not summary or not history:
        known = sorted(
            path for path, methods in spec['paths'].items()
            if isinstance(path, str) and (path.startswith('/api/student/') or path.startswith('/api/students/'))
            and isinstance(methods, dict) and 'get' in methods
        )
        if known:
            print('  GET d’estudiant presents en OpenAPI:')
            for path in known[:15]: print('    ', path)
        else:
            print('  No hi ha GET personals d’estudiant publicats en OpenAPI.')
    if not summary:
        print('  ATENCIÓ: sense consulta personal de Karma, el portal no mostrarà dades inventades.')
    if after != before:
        print('  Còpia de seguretat:', BACKUP.name)


if __name__ == '__main__':
    main()
