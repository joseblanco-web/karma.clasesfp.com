"""Integra las consultas administrativas en RoleDashboard.tsx y guarda una copia del componente anterior."""
from pathlib import Path
import sys

root = Path(__file__).resolve().parents[1]
target = root / 'frontend/src/components/RoleDashboard.tsx'
if not target.exists():
    sys.exit(f'ERROR: no existeix {target}')

text = target.read_text(encoding='utf-8')
if "import AdminReports from './AdminReports'" in text:
    print('El panell d’administració ja està integrat; no cal repetir la instal·lació.')
    sys.exit(0)

patches = [
    (
        "import { useState } from 'react'",
        "import { useState } from 'react'\nimport AdminReports from './AdminReports'",
    ),
    (
        "  | 'audit'",
        "  | 'audit'\n  | 'movements'",
    ),
    (
        "  { id: 'audit', title: 'Auditoria', description: 'Consulta del registre d’accions.' },",
        "  { id: 'audit', title: 'Auditoria', description: 'Consulta del registre d’accions.' },\n"
        "  { id: 'movements', title: 'Anotacions', description: 'Consulta global de moviments de Karma.' },",
    ),
    (
        "          {section === 'home' ? (",
        "          {user.role === 'ADMINISTRATOR' && section === 'home' ? (\n"
        "            <AdminReports mode=\"summary\" />\n"
        "          ) : section === 'home' ? (",
    ),
    (
        '          ) : (\n            <section className="placeholder-panel">',
        "          ) : user.role === 'ADMINISTRATOR' && section === 'movements' ? (\n"
        "            <AdminReports mode=\"movements\" />\n"
        "          ) : user.role === 'ADMINISTRATOR' && section === 'audit' ? (\n"
        "            <AdminReports mode=\"audit\" />\n"
        "          ) : (\n            <section className=\"placeholder-panel\">",
    ),
]

new_text = text
for before, after in patches:
    occurrences = new_text.count(before)
    if occurrences != 1:
        sys.exit(
            'ERROR: estructura diferent de la prevista en RoleDashboard.tsx. '
            f'Patró trobat {occurrences} vegades: {before!r}. '
            'No s’ha modificat cap fitxer. Envia’m aquest resultat.'
        )
    new_text = new_text.replace(before, after, 1)

backup = target.with_name('RoleDashboard.tsx.pas33.bak')
if backup.exists():
    sys.exit(f'ERROR: ja existeix la còpia {backup}. No s’ha modificat res.')
backup.write_text(text, encoding='utf-8')
target.write_text(new_text, encoding='utf-8')
print('Integració completada:', target)
print('Còpia de seguretat:', backup)
