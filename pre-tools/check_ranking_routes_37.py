#!/usr/bin/env python3
"""Comprueba en backend/openapi.json las cuatro consultas GET de clasificación, incluida la vista de proyección."""
import json
from pathlib import Path

root = Path(__file__).resolve().parents[1]
spec_path = root / 'backend/openapi.json'
if not spec_path.is_file():
    raise SystemExit('ERROR: falta backend/openapi.json; exporta OpenAPI amb python -m app.scripts.export_openapi')
spec = json.loads(spec_path.read_text(encoding='utf-8'))
paths = spec.get('paths', {})
required = [
    '/api/rankings/available-groups',
    '/api/rankings/my-group',
    '/api/rankings/groups/{group_id}',
    '/api/rankings/groups/{group_id}/projector',
]
failed = False
for path in required:
    yes = 'get' in paths.get(path, {})
    print(('OK ' if yes else 'FALTA ') + ' GET ' + path)
    failed = failed or not yes
if failed:
    raise SystemExit('ERROR: revisa la integració de FastAPI i reinicia el servidor.')
print('PAS 37 — OpenAPI: 4/4 rutes disponibles.')
