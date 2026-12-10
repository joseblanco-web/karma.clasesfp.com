"""Selección y limpieza de sesiones caducadas según el periodo de retención.

Ejecuta python -m app.scripts.cleanup_sessions [--apply] [--retention-days 7].

Ref: TFG_JOSE_BLANCO-pec2-v4.pdf | Sec. 2.8, 2.9 | RNF04"""

import argparse
from datetime import datetime, timezone
from time import time

from app.db.session import SessionLocal
from app.services.session_cleanup_service import cleanup_expired_sessions


def main() -> None:
    """Selección y limpieza de sesiones caducadas según el periodo de retención.

    Confirma la transacción en esta operación."""
    parser = argparse.ArgumentParser(
        description="Limpieza de sesiones caducadas de Karma FPGB"
    )
    parser.add_argument(
        "--retention-days", type=int, default=7,
        help="Días de conservación tras la caducidad (por defecto: 7)",
    )
    parser.add_argument(
        "--apply", action="store_true",
        help="Elimina las filas seleccionadas. Si se omite este argumento, solo se cuentan.",
    )
    args = parser.parse_args()

    if not 0 <= args.retention_days <= 365:
        parser.error("--retention-days debe estar entre 0 y 365")

    cutoff = int(time()) - args.retention_days * 86_400
    cutoff_text = datetime.fromtimestamp(cutoff, timezone.utc).isoformat()

    with SessionLocal() as db:
        if args.apply:
            # Bloquea las escrituras simultáneas antes de eliminar las sesiones.
            db.connection().exec_driver_sql("BEGIN IMMEDIATE")
        count = cleanup_expired_sessions(db, cutoff=cutoff, apply=args.apply)
        if args.apply:
            db.commit()

    action = "Sesiones eliminadas" if args.apply else "Sesiones candidatas (simulación)"
    print(f"Fecha de corte UTC: {cutoff_text}")
    print(f"Conservación tras la caducidad: {args.retention_days} días")
    print(f"{action}: {count}")


if __name__ == "__main__":
    main()
