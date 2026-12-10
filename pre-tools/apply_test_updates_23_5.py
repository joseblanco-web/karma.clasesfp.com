"""Añade la migración de sesiones a la preparación de pruebas y adapta los casos de caducidad al campo sid. Resuelve las rutas desde backend/."""
from pathlib import Path


def update_environment():
    path = Path("tests/test_karma_end_to_end.py")
    text = path.read_text(encoding="utf-8")
    added = '    apply_migration(engine, versions, "c41e1b2a93d7")'
    if added not in text:
        target = '    apply_migration(engine, versions, "0ad20e0575ab")'
        if target not in text:
            raise RuntimeError(f"No se encuentra el punto de inserción en {path}")
        text = text.replace(target, target + "\n" + added, 1)
        path.write_text(text, encoding="utf-8")
        print("Actualizada fixture environment: 3 migraciones")
    else:
        print("Fixture environment: ya preparada")


def update_password_tests():
    path = Path("tests/test_auth_password_expiry.py")
    text = path.read_text(encoding="utf-8")
    if "from tests.test_karma_end_to_end import environment" not in text:
        target = "from tests.test_auth_sessions import ("
        if target not in text:
            raise RuntimeError(f"No se encuentra la importación en {path}")
        text = text.replace(
            target,
            "from tests.test_karma_end_to_end import environment\n" + target,
            1,
        )

    # Las sesiones de prueba necesitan un identificador de 43 caracteres.
    old = '        "sv": 1,\n        "iat":'
    new = '        "sv": 1,\n        "sid": "a" * 43,\n        "iat":'
    text = text.replace(old, new)

    # Los casos con versión inválida o fecha futura también deben incluir sid.
    text = text.replace(
        '"uid": 123, "sv": True, "iat":',
        '"uid": 123, "sv": True, "sid": "a" * 43, "iat":',
    )
    text = text.replace(
        '"uid": 123, "sv": 1, "iat":',
        '"uid": 123, "sv": 1, "sid": "a" * 43, "iat":',
    )
    # Los cuatro casos deben alcanzar la validación temporal.
    if text.count('"sid": "a" * 43') < 4:
        raise RuntimeError(
            f"No se reconocieron los cuatro casos de timestamp de {path}. "
            "Adapta sus payloads manualmente, añadiendo sid='a'*43."
        )
    path.write_text(text, encoding="utf-8")
    print("Pruebas de caducidad: secret sid v2 actualizado")


if __name__ == "__main__":
    update_environment()
    update_password_tests()
