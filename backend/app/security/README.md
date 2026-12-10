# app/security

Primitivas de autenticación: hash de contraseñas y firma, lectura y caducidad de la cookie.

## Trazabilidad

Ref: TFG_JOSE_BLANCO-pec2-v4.pdf | Sec. 2.4, 2.8 | CU01, CU02, CU03, RF01, RF35, RNF03, RNF04, RNF11

Las referencias identifican la responsabilidad o el escenario relacionado. La cobertura de una regla se comprueba en el servicio y sus pruebas.

## Inventario

| Archivo | Responsabilidad | Relación con la PEC2 | Documentación de esta revisión |
|---|---|---|---|
| [__init__.py](__init__.py) | Primitivas de autenticación: hash de contraseñas y firma, lectura y caducidad de la cookie. | RNF11 | Docstring de módulo, 0 nuevas de símbolo, 0 ampliadas. |
| [passwords.py](passwords.py) | Generación y verificación de hashes Argon2id. | CU01, CU03, RNF03 | Docstring de módulo, 0 nuevas de símbolo, 0 ampliadas. |
| [session_cookie.py](session_cookie.py) | Firma de la cookie y validación de su estructura, antigüedad e inactividad. | CU01, CU02, RF01, RF35, RNF04 | Docstring de módulo, 1 nuevas de símbolo, 0 ampliadas. |

## Notas de contraste

Los plazos concretos y el formato de la cookie son decisiones de implementación. La seguridad del transporte de RNF20 debe comprobarse en el despliegue.

## Símbolos

### [passwords.py](passwords.py)

- `hash_password` — Genera un hash Argon2id de la contraseña.
- `verify_password` — Comprueba una contraseña frente a su hash.

### [session_cookie.py](session_cookie.py)

- `valid_session_secret` — El secreto de token_urlsafe(32) tiene 43 caracteres URL-safe.
- `SessionData` — Datos verificados de la cookie: cuenta, versión, secreto de sesión e instantes de emisión y actividad.
- `create_session` — Firma la sesión persistida sin alterar su identidad original.
- `read_session` — Valida firma, formato, inactividad y duración absoluta.
