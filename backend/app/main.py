"""Registro de routers, contrato de errores y comprobación de disponibilidad.

Ref: TFG_JOSE_BLANCO-pec2-v4.pdf | Sec. 2.8 | RNF11"""


from os import getenv
from pathlib import Path

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from starlette.exceptions import HTTPException
from app.api.auth import router as auth_router
from app.api.admin import router as admin_router
from app.api.admin_groups import router as admin_groups_router
from app.api.admin_students import router as admin_students_router
from app.api.admin_enrollments import router as admin_enrollments_router
from app.api.admin_teaching_assignments import (
    router as admin_teaching_assignments_router
)
from app.api.admin_behaviors import (
    router as admin_behaviors_router
)
from app.api.teacher_karma import (
    router as teacher_karma_router
)
from app.api.teacher_enrollments import (
    router as teacher_enrollments_router
)
from app.api.admin_reports import (
    router as admin_reports_router
)
from app.api.teacher_groups import (
    router as teacher_groups_router
)
from app.core.error_handlers import register_error_handlers
from app.core.openapi_errors import (
    install_openapi_error_documentation,
)
from app.api.teacher_behavior_catalog import (
    router as teacher_behavior_catalog_router,
)

app = FastAPI(
    title="Karma FPGB",
    description="API REST para la gestión de Karma en FPGB",
    version="0.1.0",
)
app.include_router(auth_router)
app.include_router(admin_router)
app.include_router(admin_groups_router)
app.include_router(admin_students_router)
app.include_router(admin_enrollments_router)
app.include_router(admin_teaching_assignments_router)
app.include_router(admin_behaviors_router)
app.include_router(teacher_karma_router)
app.include_router(teacher_enrollments_router)
app.include_router(admin_reports_router)
app.include_router(teacher_groups_router)
app.include_router(teacher_behavior_catalog_router)

from app.api.student_account_portal import router as student_account_portal_router
app.include_router(student_account_portal_router)

from app.api.group_ranking import router as group_ranking_router
app.include_router(group_ranking_router)
from app.api.admin_levels_37_3 import router as admin_levels_router
from app.api.admin_system_37_3 import router as admin_system_router
app.include_router(admin_levels_router)
app.include_router(admin_system_router)
from app.api.classroom_credentials import router as classroom_credentials_router
app.include_router(classroom_credentials_router)
from app.api.admin_backup import router as admin_backup_router
app.include_router(admin_backup_router)
register_error_handlers(app)
install_openapi_error_documentation(app)

@app.get("/api/health", summary="Comprobar el estado del servicio")
def health():
    """Comprobar el estado del servicio."""
    return {
        "status": "ok",
        "service": "karma-fpgb-backend",
    }


if getenv("KARMA_SERVE_FRONTEND") == "1":
    dist = Path(__file__).resolve().parents[2] / "frontend" / "dist"
    if not (dist / "index.html").is_file() or not (dist / "assets").is_dir():
        raise RuntimeError("Falta el frontend compilado en frontend/dist.")
    frontend = StaticFiles(directory=dist)
    reserved_paths = {"/api", "/docs", "/redoc", "/openapi.json"}

    @app.middleware("http")
    async def serve_frontend(request, call_next):
        path = request.url.path
        namespace = "/" + path.split("/", 2)[1]
        if request.method not in {"GET", "HEAD"} or namespace in reserved_paths:
            return await call_next(request)

        try:
            return await frontend.get_response(path.lstrip("/") or "index.html", request.scope)
        except HTTPException as error:
            if error.status_code != 404:
                return await call_next(request)

        if (
            namespace != "/assets"
            and not Path(path).suffix
            and "text/html" in request.headers.get("accept", "")
        ):
            return await frontend.get_response("index.html", request.scope)
        return await call_next(request)
else:
    @app.get("/", summary="Consultar la versión de la aplicación")
    def root():
        """Consultar la versión de la aplicación."""
        return {
            "application": "Karma FPGB",
            "version": "0.1.0",
        }
