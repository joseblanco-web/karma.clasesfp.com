#!/usr/bin/env python3
"""Registra el router de clasificación en FastAPI e incorpora GroupRanking a la navegación de los tres perfiles."""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MAIN = ROOT / 'backend/app/main.py'
DASH = ROOT / 'frontend/src/components/RoleDashboard.tsx'
ROUTER = ROOT / 'backend/app/api/group_ranking.py'
UI = ROOT / 'frontend/src/components/GroupRanking.tsx'
API = ROOT / 'frontend/src/api/groupRanking.ts'
STYLE = ROOT / 'frontend/src/components/GroupRanking.css'
IMPORT = 'from app.api.group_ranking import router as group_ranking_router'
REGISTER = 'app.include_router(group_ranking_router)'
UI_IMPORT = "import GroupRanking from './GroupRanking'"
ROUTE = (
    "          ) : section === 'ranking' && (user.role === 'STUDENT' || user.role === 'TEACHER' || user.role === 'ADMINISTRATOR') ? (\n"
    "            <GroupRanking role={user.role === 'STUDENT' ? 'STUDENT' : user.role === 'TEACHER' ? 'TEACHER' : 'ADMINISTRATOR'} />\n"
)
ROUTE_ANCHOR = '          ) : (\n            <section className="placeholder-panel">'


def error(msg: str) -> None:
    raise SystemExit('PAS 37 — ERROR: ' + msg + ' No he modificat cap fitxer.')


def patch_main(source: str) -> str:
    exists_import, exists_router = IMPORT in source, REGISTER in source
    if exists_import or exists_router:
        if exists_import and exists_router and source.count(IMPORT) == 1 and source.count(REGISTER) == 1:
            return source
        error('backend/app/main.py conté una integració parcial del rànquing.')
    try:
        tree = ast.parse(source)
    except SyntaxError as cause:
        error(f'backend/app/main.py no és vàlid: {cause}')
    app_nodes = [node for node in tree.body
                 if isinstance(node, ast.Assign)
                 and any(isinstance(t, ast.Name) and t.id == 'app' for t in node.targets)
                 and isinstance(node.value, ast.Call)
                 and (isinstance(node.value.func, ast.Name) and node.value.func.id == 'FastAPI'
                      or isinstance(node.value.func, ast.Attribute) and node.value.func.attr == 'FastAPI')]
    if len(app_nodes) != 1:
        error('No identifique exactament un app = FastAPI(...) en backend/app/main.py.')
    registered = [node for node in tree.body
                  if isinstance(node, ast.Expr) and isinstance(node.value, ast.Call)
                  and isinstance(node.value.func, ast.Attribute)
                  and isinstance(node.value.func.value, ast.Name)
                  and node.value.func.value.id == 'app' and node.value.func.attr == 'include_router']
    line = max((node.end_lineno or node.lineno for node in registered),
               default=app_nodes[0].end_lineno or app_nodes[0].lineno)
    lines = source.splitlines(keepends=True)
    lines.insert(line, '\n' + IMPORT + '\n' + REGISTER + '\n')
    result = ''.join(lines)
    try:
        ast.parse(result)
    except SyntaxError as cause:
        error(f'La inserció del router produïx un error Python: {cause}')
    return result


def insert_nav(source: str, list_name: str) -> str:
    expression = (
        rf"(?ms)^(?P<head>[ \t]*const\s+{list_name}(?:\s*:\s*NavItem\[\])?\s*=\s*\[\s*\n)"
        rf"(?P<items>.*?)(?P<foot>^[ \t]*\][ \t]*;?[ \t]*$)"
    )
    matches = list(re.finditer(expression, source))
    if len(matches) != 1:
        error(f'No reconec l’array {list_name} (coincidències: {len(matches)}).')
    match = matches[0]
    entries = match.group('items')
    if not re.search(r'\bHOME\s*,', entries):
        error(f'{list_name} no conté HOME.')
    if re.search(r"\bid\s*:\s*'ranking'", entries):
        return source
    new_entry = "  { id: 'ranking', title: 'Rànquing', description: 'Classificació per grup amb les dades autoritzades.' },\n"
    return source[:match.start('foot')] + new_entry + source[match.start('foot'):]


def patch_dashboard(source: str) -> str:
    new = source
    if UI_IMPORT not in new:
        anchor = "import AdminCatalogs from './AdminCatalogs'"
        if new.count(anchor) != 1:
            error('No reconec el punt d’inserció de la importació GroupRanking.')
        new = new.replace(anchor, anchor + '\n' + UI_IMPORT, 1)
    elif new.count(UI_IMPORT) != 1:
        error('La importació GroupRanking apareix més d’una vegada.')

    if "  | 'ranking'" not in new:
        m = re.search(r"(?m)^(?P<indent>[ \t]*)\|[ \t]*'my-karma'[ \t]*$", new)
        if not m:
            error('No reconec la unió de tipus SectionId.')
        new = new[:m.end()] + '\n' + m.group('indent') + "| 'ranking'" + new[m.end():]
    for name in ('ADMIN_ITEMS', 'TEACHER_ITEMS', 'STUDENT_ITEMS'):
        new = insert_nav(new, name)
    if ROUTE not in new:
        if new.count(ROUTE_ANCHOR) != 1:
            error('No reconec el punt d’inserció de la pantalla (placeholder).')
        new = new.replace(ROUTE_ANCHOR, ROUTE + ROUTE_ANCHOR, 1)
    if new.count(UI_IMPORT) != 1 or new.count(ROUTE) != 1:
        error('La integració duplicaria la vista de Rànquing.')
    return new


def main() -> None:
    for path in (MAIN, DASH, ROUTER, UI, API, STYLE):
        if not path.is_file():
            error(f'No existix {path.relative_to(ROOT)}. Descomprimix el paquet en l’arrel del projecte.')
    main_before = MAIN.read_text(encoding='utf-8')
    dash_before = DASH.read_text(encoding='utf-8')
    main_after = patch_main(main_before)
    dash_after = patch_dashboard(dash_before)
    changes = ((MAIN, main_before, main_after), (DASH, dash_before, dash_after))
    # Las copias de destino se comprueban antes de escribir los cambios.
    for path, before, after in changes:
        backup = path.with_name(path.name + '.pas37.bak')
        if before != after and backup.exists():
            error(f'Ja existix la còpia de seguretat {backup.relative_to(ROOT)}.')
    for path, before, after in changes:
        if before != after:
            path.with_name(path.name + '.pas37.bak').write_text(before, encoding='utf-8')
            path.write_text(after, encoding='utf-8')
    print('PAS 37 — Rànquing integrat correctament.')
    print('  GET /api/rankings/available-groups — TEACHER / ADMINISTRATOR')
    print('  GET /api/rankings/groups/{group_id} — TEACHER / ADMINISTRATOR')
    print('  GET /api/rankings/groups/{group_id}/projector — àlies sempre')
    print('  GET /api/rankings/my-group — STUDENT, àlies sempre')
    print('  Menús ADMIN_ITEMS / TEACHER_ITEMS / STUDENT_ITEMS: Rànquing')
    print('  Main modificat:', main_before != main_after)
    print('  Dashboard modificat:', dash_before != dash_after)
    print('  No calen migracions Alembic.')
    print('  Reinicia FastAPI, actualitza OpenAPI i executa npm run build.')


if __name__ == '__main__':
    main()
