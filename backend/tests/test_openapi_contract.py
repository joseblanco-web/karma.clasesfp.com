"""Pruebas de exportación del contrato público generado por FastAPI para el cliente y las pruebas.

Pruebas del contrato OpenAPI de Karma FPGB.

Son pruebas de metadatos: no se conectan a SQLite ni modifican datos.
Ejecutar: python -m pytest tests/test_openapi_contract.py -v

Ref: TFG_JOSE_BLANCO-pec2-v4.pdf | Sec. 2.8, 2.9 | RNF11"""

import pytest

from app.main import app


@pytest.fixture(scope="module")
def spec():
    """Obtiene el contrato OpenAPI de la aplicación para las aserciones."""
    return app.openapi()


def test_openapi_is_valid_basic_structure(spec):
    """El contrato contiene la estructura básica de OpenAPI."""
    assert spec["openapi"].startswith("3.")
    assert spec["paths"]
    assert spec.get("components", {}).get("schemas")


@pytest.mark.parametrize(
    ("method", "path"),
    [
        ("post", "/api/auth/login"),
        ("get", "/api/auth/me"),
        ("post", "/api/auth/change-password"),
        ("get", "/api/teacher/groups"),
        ("get", "/api/teacher/groups/{group_id}/students"),
        ("post", "/api/teacher/karma-transactions"),
        ("post", "/api/teacher/karma-transactions/{transaction_id}/cancel"),
        ("get", "/api/admin/karma-transactions"),
        ("get", "/api/admin/audit-logs"),
    ],
)
def test_core_endpoints_are_in_contract(spec, method, path):
    """Las operaciones principales figuran en el contrato."""
    assert path in spec["paths"], f"No está documentado: {path}"
    assert method in spec["paths"][path], f"No está documentado: {method} {path}"


def test_operation_ids_are_unique(spec):
    """Cada operación tiene un identificador único."""
    ids = [
        detail["operationId"]
        for path_details in spec["paths"].values()
        for method, detail in path_details.items()
        if method in {"get", "post", "patch", "put", "delete"}
    ]
    assert len(ids) == len(set(ids)), "Hay operationId duplicados"


def test_get_operations_do_not_declare_request_body(spec):
    """Las consultas GET no declaran cuerpo de petición."""
    for path, item in spec["paths"].items():
        if "get" in item:
            assert "requestBody" not in item["get"], path


def test_sensitive_fields_not_exposed_in_userread(spec):
    """El esquema público de cuenta excluye secretos."""
    user_read = spec["components"]["schemas"]["UserRead"]
    fields = set(user_read.get("properties", {}))
    assert "id" in fields
    assert not fields.intersection({
        "password", "password_hash", "session_secret", "session_version",
    }), fields


def test_cookie_security_is_documented_for_protected_operations(spec):
    """Las operaciones protegidas documentan la cookie de sesión."""
    schemes = spec.get("components", {}).get("securitySchemes", {})
    assert "KarmaSession" in schemes, (
        "OpenAPI no documenta la cookie de autenticación. "
        "Añade APIKeyCookie + Security en get_authenticated_user."
    )
    scheme = schemes["KarmaSession"]
    assert scheme["type"] == "apiKey"
    assert scheme["in"] == "cookie"
    assert scheme["name"] == "karma_session"

    for method, path in (
        ("get", "/api/auth/me"),
        ("post", "/api/auth/change-password"),
        ("get", "/api/teacher/groups"),
        ("post", "/api/teacher/karma-transactions"),
        ("get", "/api/admin/audit-logs"),
    ):
        security = spec["paths"][path][method].get("security", [])
        assert any("KarmaSession" in rule for rule in security), (
            f"Sin esquema de cookie declarado: {method.upper()} {path}"
        )

    # El login no requiere una sesión previa.
    assert not spec["paths"]["/api/auth/login"]["post"].get("security")


@pytest.mark.parametrize(
    ("method", "path"),
    [
        ("post", "/api/auth/login"),
        ("post", "/api/auth/change-password"),
        ("post", "/api/teacher/karma-transactions"),
        ("post", "/api/teacher/karma-transactions/{transaction_id}/cancel"),
    ],
)
def test_write_header_is_described(spec, method, path):
    """El contrato describe la cabecera de las escrituras."""
    parameters = spec["paths"][path][method].get("parameters", [])
    assert any(
        p.get("in") == "header" and p.get("name", "").lower() == "x-karma-request"
        for p in parameters
    ), f"Falta cabecera documentada: {method.upper()} {path}"
