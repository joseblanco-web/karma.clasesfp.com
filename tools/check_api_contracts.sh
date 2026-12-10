#!/usr/bin/env bash
# Comprueba que los contratos generados están versionados y al día.
set -euo pipefail
cd "$(dirname "$0")/.."
( cd backend && python -m app.scripts.export_openapi )
( cd frontend && npm run api:types )
# TODO(PEC2): contrastar también las rutas y métodos de las configuraciones
# administrativas de frontend/src/api con las operaciones de backend/openapi.json (RNF11).
if ! git diff --exit-code -- backend/openapi.json frontend/src/api/schema.d.ts; then
  echo "ERROR: OpenAPI y TypeScript han cambiado. Añade los archivos generados a la PR y repite la comprobación." >&2
  exit 1
fi
echo "OK: contratos OpenAPI y TypeScript sincronizados con el código."
