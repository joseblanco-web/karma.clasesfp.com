"""Registra el router del portal del alumnado, integra la vinculación de cuentas en AdminAcademic y actualiza la configuración de las consultas personales."""
from __future__ import annotations

import ast
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MAIN = ROOT / 'backend/app/main.py'
BACKEND = ROOT / 'backend/app/api/student_account_portal.py'
ACADEMIC = ROOT / 'frontend/src/components/AdminAcademic.tsx'
ACCOUNT_COMPONENT = ROOT / 'frontend/src/components/AdminStudentAccount.tsx'
ACCOUNT_API = ROOT / 'frontend/src/api/studentAccountLink.ts'
SUMMARY_CONFIG = ROOT / 'frontend/src/api/studentKarmaConfig.ts'
SUMMARY_API = ROOT / 'frontend/src/api/studentKarma.ts'
SPEC = ROOT / 'backend/openapi.json'

IMPORT = 'from app.api.student_account_portal import router as student_account_portal_router'
REGISTER = 'app.include_router(student_account_portal_router)'


def fail(reason: str) -> None:
    raise SystemExit('PAS 36.1 — ERROR: ' + reason)


def once(src: str, needle: str, replacement: str, location: str) -> str:
    matches = src.count(needle)
    if matches != 1:
        fail(f'{location}: punt d’inserció no reconegut ({matches} coincidències). Cap fitxer modificat.')
    return src.replace(needle, replacement, 1)


def patch_main(src: str) -> str:
    if IMPORT in src or REGISTER in src:
        if IMPORT in src and REGISTER in src and src.count(IMPORT) == 1 and src.count(REGISTER) == 1:
            return src
        fail('El backend ja conté una integració incompleta. Cap fitxer modificat.')
    try:
        tree = ast.parse(src)
    except SyntaxError as exc:
        fail(f'backend/app/main.py no es pot analitzar: {exc}')
    app_nodes = []
    for node in tree.body:
        if isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id == 'app' for t in node.targets):
            if isinstance(node.value, ast.Call) and (isinstance(node.value.func, ast.Name) and node.value.func.id == 'FastAPI'
                or isinstance(node.value.func, ast.Attribute) and node.value.func.attr == 'FastAPI'):
                app_nodes.append(node)
    if len(app_nodes) != 1:
        fail('No he pogut identificar exactament una declaració «app = FastAPI(...)» en backend/app/main.py. Cap fitxer modificat.')
    anchor = app_nodes[0]
    app_line = anchor.end_lineno or anchor.lineno
    registrations = []
    for node in tree.body:
        if (isinstance(node, ast.Expr) and isinstance(node.value, ast.Call)
            and isinstance(node.value.func, ast.Attribute)
            and isinstance(node.value.func.value, ast.Name)
            and node.value.func.value.id == 'app' and node.value.func.attr == 'include_router'):
            registrations.append(node)
    # El router se registra después del último include_router para respetar el orden de importación.
    line = max((node.end_lineno or node.lineno for node in registrations), default=app_line)
    lines = src.splitlines(keepends=True)
    lines.insert(line, f'\n{IMPORT}\n{REGISTER}\n')
    patched = ''.join(lines)
    try:
        ast.parse(patched)
    except SyntaxError as exc:
        fail(f'La integració del backend produiria un error de sintaxi: {exc}')
    return patched


def patch_academic(src: str) -> str:
    anchor = "import AdminAcademicEditor from './AdminAcademicEditor'"
    imp = "import AdminStudentAccount from './AdminStudentAccount'"
    if imp not in src:
        src = once(src, anchor, anchor + '\n' + imp, 'AdminAcademic import')

    anchor_state = '  const [selectedId, setSelectedId] = useState<number | null>(null)'
    new_state = '  const [linkingId, setLinkingId] = useState<number | null>(null)'
    if new_state not in src:
        src = once(src, anchor_state, anchor_state + '\n' + new_state, 'AdminAcademic state')

    link_record = '  const linkingStudent = records?.items.find((record) => academicId(record) === linkingId) ?? null'
    selected = '  const selected = records?.items.find((record) => academicId(record) === selectedId) ?? null'
    if link_record not in src:
        src = once(src, selected, selected + '\n' + link_record, 'AdminAcademic lookup')

    # El cambio de pestaña o la recarga cierran el formulario de vinculación.
    switch = "    setTab(key)\n    setSearch('')"
    if "    setTab(key)\n    setLinkingId(null)\n    setSearch('')" not in src:
        src = once(src, switch, "    setTab(key)\n    setLinkingId(null)\n    setSearch('')", 'AdminAcademic switchTab')
    refresh = "  function refresh(message?: string) {\n    setEditing(null)"
    if "  function refresh(message?: string) {\n    setLinkingId(null)\n    setEditing(null)" not in src:
        src = once(src, refresh, "  function refresh(message?: string) {\n    setLinkingId(null)\n    setEditing(null)", 'AdminAcademic refresh')

    anchor_row = "                          {id !== null && tab === 'students' && academicEntities.enrollments.create && ("
    button = ("                          {id !== null && tab === 'students' && (\n"
        "                            <button type=\"button\" className=\"button-secondary\" disabled={busy || editing !== null}\n"
        "                              onClick={() => { setSelectedId(null); setPendingToggle(null); setLinkingId(id) }}>\n"
        "                              Vincular compte\n"
        "                            </button>\n"
        "                          )}\n")
    if '                              Vincular compte' not in src:
        src = once(src, anchor_row, button + anchor_row, 'AdminAcademic botó')

    anchor_form = '      {pendingToggle !== null && toggled && ('
    form = ("      {tab === 'students' && linkingId !== null && linkingStudent && (\n"
        "        <AdminStudentAccount key={linkingId} studentId={linkingId}\n"
        "          studentName={[academicText(linkingStudent, 'first_name'), academicText(linkingStudent, 'last_name')].filter(Boolean).join(' ') || `Alumne #${linkingId}`}\n"
        "          currentUserId={typeof linkingStudent.user_id === 'number' ? linkingStudent.user_id : null}\n"
        "          onClose={() => setLinkingId(null)} onSaved={(message) => refresh(message)} />\n"
        "      )}\n")
    if '<AdminStudentAccount key={linkingId}' not in src:
        src = once(src, anchor_form, form + anchor_form, 'AdminAcademic formulari')
    return src


def patch_history_api(src: str) -> str:
    old = 'return { items: list, paginated: true, total: num(response.total) }'
    updated = 'return { items: list, paginated: response.paginated === true || (num(response.total) !== null && (num(response.total) ?? 0) > list.length), total: num(response.total) }'
    if updated not in src:
        src = once(src, old, updated, 'studentKarma.ts paginació')
    return src


def main() -> None:
    for file in (MAIN, BACKEND, ACADEMIC, ACCOUNT_COMPONENT, ACCOUNT_API, SUMMARY_CONFIG, SUMMARY_API, SPEC):
        if not file.is_file():
            fail(f'Falta {file.relative_to(ROOT)}. Confirma que has descomprimit el paquet i exportat OpenAPI.')
    try:
        contract = json.loads(SPEC.read_text(encoding='utf-8'))
    except (OSError, ValueError) as exc:
        fail(f'OpenAPI no es pot llegir: {exc}')
    if not isinstance(contract, dict) or not isinstance(contract.get('paths'), dict):
        fail('OpenAPI no conté paths vàlids.')
    endpoints = {
        '/api/admin/students/{student_id}/account': 'put',
        '/api/student/me/karma-summary': 'get',
        '/api/student/me/karma-transactions': 'get',
    }
    if IMPORT not in MAIN.read_text(encoding='utf-8'):
        for path, method in endpoints.items():
            if method in contract['paths'].get(path, {}):
                fail(f'Ja hi ha {method.upper()} {path}. Evite duplicar una ruta existent.')

    source_main = MAIN.read_text(encoding='utf-8')
    source_academic = ACADEMIC.read_text(encoding='utf-8')
    source_history = SUMMARY_API.read_text(encoding='utf-8')
    after_main = patch_main(source_main)
    after_academic = patch_academic(source_academic)
    after_history = patch_history_api(source_history)

    summary_path = '/api/student/me/karma-summary'
    history_path = '/api/student/me/karma-transactions'
    config_new = (
        '/** Endpoints personals integrats amb FastAPI pel pas 36.1. */\n'
        'export const studentKarmaConfig: { summaryPath: string | null; historyPath: string | null } = '
        + json.dumps({'summaryPath': summary_path, 'historyPath': history_path}, ensure_ascii=False, indent=2) + '\n'
    )
    changes = [(MAIN, source_main, after_main), (ACADEMIC, source_academic, after_academic),
               (SUMMARY_API, source_history, after_history),
               (SUMMARY_CONFIG, SUMMARY_CONFIG.read_text(encoding='utf-8'), config_new)]
    for path, before, after in changes:
        backup = path.with_name(path.name + '.pas36_1.bak')
        if before != after and backup.exists():
            fail(f'Ja existix la còpia {backup.relative_to(ROOT)}. No sobreescric cap còpia ni cap fitxer.')
    for path, before, after in changes:
        if before != after:
            path.with_name(path.name + '.pas36_1.bak').write_text(before, encoding='utf-8')
            path.write_text(after, encoding='utf-8')
    print('PAS 36.1 — Integració efectuada.')
    print('  PUT /api/admin/students/{student_id}/account')
    print('  GET /api/student/me/karma-summary')
    print('  GET /api/student/me/karma-transactions')
    print('  Administració > Alumnat > Vincular compte')
    print('  No cal migració de la base de dades.')
    print('  REINICIA FastAPI, exporta OpenAPI i executa les proves abans d’utilitzar-lo amb dades reals.')


if __name__ == '__main__':
    main()
