"""Contratos Pydantic. Selección de grupos, alumnado, resumen de karma e historial exportable.

Ref: TFG_JOSE_BLANCO-pec2-v4.pdf | Sec. 2.4, 2.8 | CU04, CU08, CU09, RF21, RF23, RF27, RF44, BR06, BR07"""


from pydantic import BaseModel, Field


class TeacherGroupRead(BaseModel):
    """Grupo asignado al profesor."""

    id: int
    name: str
    academic_year: str
    active_students: int


class TeacherGroupStudentRead(BaseModel):
    """Estudiante matriculado en un grupo docente."""

    enrollment_id: int
    student_id: int
    group_id: int

    first_name: str
    last_name: str
    alias: str

    initial_karma: int
    net_points: int
    current_karma: int

    level_name: str | None = None
    level_indicator: str | None = None


class LevelDistributionRead(BaseModel):
    """Número de matrículas que pertenecen a un nivel en el grupo consultado.

    Campos: level_name, level_indicator, students."""
    level_name: str
    level_indicator: str
    students: int


class FrequentBehaviorRead(BaseModel):
    """Conducta y frecuencia en el periodo del resumen.

    Campos: behavior_name, points, occurrences."""
    behavior_name: str
    points: int
    occurrences: int


class TeacherGroupSummaryRead(BaseModel):
    """Indicadores agregados del grupo para las matrículas activas."""

    group_id: int
    active_students: int
    total_initial_karma: int
    total_current_karma: int
    average_current_karma: float | None
    minimum_current_karma: int | None
    maximum_current_karma: int | None
    positive_movements: int
    negative_movements: int
    cancelled_movements: int
    level_distribution: list[LevelDistributionRead] = Field(default_factory=list)
    period_start: str | None = None
    period_end: str | None = None
    frequent_behaviors: list[FrequentBehaviorRead] = Field(default_factory=list)
