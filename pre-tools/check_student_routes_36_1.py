"""Comprueba la vinculación de cuentas (PUT) y las consultas personales de saldo e historial (GET) en el contrato exportado."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = ROOT / 'backend/openapi.json'
if not spec.is_file():
    raise SystemExit('Falta backend/openapi.json; executa primer export_openapi.')
paths = json.loads(spec.read_text(encoding='utf-8')).get('paths', {})
expected = [
    ('put', '/api/admin/students/{student_id}/account'),
    ('get', '/api/student/me/karma-summary'),
    ('get', '/api/student/me/karma-transactions'),
]
missing = []
for method, url in expected:
    found = method in paths.get(url, {})
    print(('OK    ' if found else 'FALTA ') + method.upper() + ' ' + url)
    if not found:
        missing.append((method, url))
if missing:
    raise SystemExit('Falten rutes al contracte real. Revisa la importació en app/main.py i reinicia FastAPI.')
print('PAS 36.1: les tres rutes estan publicades.')
