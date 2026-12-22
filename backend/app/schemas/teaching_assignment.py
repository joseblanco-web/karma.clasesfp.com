"""Contratos Pydantic. Asignaciones que delimitan en qué grupos puede operar una cuenta docente.

Ref: TFG_JOSE_BLANCO-pec2-v4.pdf | Sec. 2.4, 2.8 | CU17, RF32, RF33, BR06"""


from pydantic import BaseModel, ConfigDict, Field


class TeachingAssignmentCreate(BaseModel):
    """Datos para asignar un profesor a un grupo."""

    model_config = ConfigDict(extra="forbid")

    teacher_user_id: int = Field(gt=0)
    group_id: int = Field(gt=0)


class TeachingAssignmentRead(BaseModel):
    """Datos públicos de una asignación docente."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    teacher_user_id: int
    group_id: int
    is_active: bool


class TeachingAssignmentStatusRequest(BaseModel):
    """Cambio de estado con control de concurrencia."""

    model_config = ConfigDict(extra="forbid")

    expected: TeachingAssignmentRead


class TeachingAssignmentListItem(TeachingAssignmentRead):
    """Asignación con contexto y disponibilidad del borrado administrativo."""

    can_delete: bool
    teacher_name: str
    group_name: str
    academic_year: str
