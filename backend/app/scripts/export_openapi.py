"""Exportación del contrato público generado por FastAPI para el cliente y las pruebas.

Ref: TFG_JOSE_BLANCO-pec2-v4.pdf | Sec. 2.8, 2.9 | RNF11"""


import json
from pathlib import Path

from app.main import app


def main():
    """Exportación del contrato público generado por FastAPI para el cliente y las pruebas."""
    backend_dir = Path(__file__).resolve().parents[2]
    output = backend_dir / "openapi.json"

    specification = app.openapi()

    output.write_text(
        json.dumps(
            specification,
            ensure_ascii=False,
            indent=2,
            sort_keys=True,
        ) + "\n",
        encoding="utf-8",
    )

    print("Contrato generado:", output)
    print("OpenAPI:", specification["openapi"])
    print("Endpoints:", len(specification["paths"]))
    print(
        "Esquemas:",
        len(specification["components"]["schemas"]),
    )


if __name__ == "__main__":
    main()
