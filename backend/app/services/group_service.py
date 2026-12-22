"""Identidad del grupo, curso académico y estado operativo.

Ref: TFG_JOSE_BLANCO-pec2-v4.pdf | Sec. 2.4, 2.7, 2.8 | CU15, RF04, BR02"""


from datetime import datetime, timezone

from sqlalchemy import delete, func, select
from sqlalchemy.exc import IntegrityError

from app.core.error_handlers import LocalizedError
from app.db.session import SessionLocal
from app.models import Group, SystemSettings, AuditLog
from app.schemas.group import GroupCreate, GroupRead, GroupUpdate


GROUP_CAN_BE_DELETED = ~Group.enrollments.any() & ~Group.teaching_assignments.any()


class GroupNotFoundError(LocalizedError):
    """El grupo solicitado ya no existe."""


class GroupConflictError(LocalizedError):
    """Error de dominio que interrumpe la operación de identidad del grupo, curso académico y estado operativo."""
    pass


class GroupConfigurationError(LocalizedError):
    """Error de dominio que interrumpe la operación de identidad del grupo, curso académico y estado operativo."""
    pass


def create_group(
    data: GroupCreate,
    administrator_id: int,
) -> GroupRead:
    """Crea un grupo y registra la operación.

    Confirma la transacción en esta operación."""

    try:
        with SessionLocal() as db:
            db.connection().exec_driver_sql(
                "BEGIN IMMEDIATE"
            )

            settings = db.get(SystemSettings, 1)

            if settings is None:
                raise GroupConfigurationError(
                    "No existe configuración del sistema", code="GROUP_CONFIGURATION"
                )

            # Solo se permite crear grupos del curso
            # actual o del curso académico siguiente.
            start_year = int(
                settings.current_academic_year[:4]
            )

            next_year = (
                f"{start_year + 1:04d}-"
                f"{start_year + 2:04d}"
            )

            allowed_years = {
                settings.current_academic_year,
                next_year,
            }

            if data.academic_year not in allowed_years:
                raise GroupConflictError(
                    "Solo pueden crearse grupos del "
                    "curso actual o del siguiente", code="GROUP_YEAR"
                )

            existing = db.scalar(
                select(Group.id).where(
                    Group.name == data.name,
                    Group.academic_year == data.academic_year,
                )
            )

            if existing is not None:
                raise GroupConflictError(
                    "Ya existe un grupo con ese nombre "
                    "en el curso académico indicado", code="GROUP_DUPLICATE"
                )

            # No reutilizar un ID que siga identificado en la auditoría.
            highest_group_id = db.scalar(select(func.max(Group.id))) or 0
            highest_audited_id = db.scalar(select(func.max(AuditLog.entity_id)).where(
                AuditLog.entity_type == "Group",
            )) or 0
            group = Group(
                id=max(highest_group_id, highest_audited_id) + 1,
                name=data.name,
                academic_year=data.academic_year,
            )

            db.add(group)
            db.flush()

            audit = AuditLog(
                user_id=administrator_id,
                action="CREATE",
                entity_type="Group",
                entity_id=group.id,
                created_at=datetime.now(
                    timezone.utc
                ).strftime("%Y-%m-%dT%H:%M:%S.%fZ"),
                old_values=None,
                new_values={
                    "name": group.name,
                    "academic_year": group.academic_year,
                },
            )

            db.add(audit)
            db.commit()

            return GroupRead.model_validate(group)

    except IntegrityError as exc:
        raise GroupConflictError(
            "La base de datos ha rechazado "
            "la creación del grupo", code="GROUP_CREATE_REJECTED"
        ) from exc


def update_group(group_id: int, data: GroupUpdate, administrator_id: int) -> GroupRead:
    """Cambia solo el nombre y conserva el ID, el curso, las matrículas y las asignaciones.

    Confirma la transacción en esta operación."""
    try:
        with SessionLocal() as db:
            db.connection().exec_driver_sql("BEGIN IMMEDIATE")
            group = db.get(Group, group_id)
            if group is None:
                raise GroupConflictError("El grupo no existe.", code="GROUP_NOT_FOUND")
            if group.name == data.name:
                return GroupRead.model_validate(group)
            collision = db.scalar(select(Group.id).where(
                Group.academic_year == group.academic_year,
                Group.name == data.name,
                Group.id != group_id,
            ))
            if collision is not None:
                raise GroupConflictError("Ya existe un grupo con ese nombre en el mismo curso.", code="GROUP_DUPLICATE")
            previous_name = group.name
            group.name = data.name
            db.add(AuditLog(
                user_id=administrator_id,
                action="UPDATE",
                entity_type="Group",
                entity_id=group.id,
                created_at=datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%fZ"),
                old_values={"name": previous_name},
                new_values={"name": group.name},
            ))
            result = GroupRead.model_validate(group)
            db.commit()
            return result
    except IntegrityError as exc:
        raise GroupConflictError("Ya existe un grupo con ese nombre en el mismo curso.", code="GROUP_DUPLICATE") from exc


def set_group_active(
    group_id: int, active: bool, expected_active: bool, administrator_id: int,
) -> GroupRead:
    """Cambia el estado y conserva las matrículas y asignaciones.

    Confirma la transacción en esta operación."""
    with SessionLocal() as db:
        db.connection().exec_driver_sql("BEGIN IMMEDIATE")
        group = db.get(Group, group_id)
        if group is None:
            raise GroupConflictError("El grupo no existe.", code="GROUP_NOT_FOUND")
        if group.is_active != expected_active:
            raise GroupConflictError("El estado del grupo ha cambiado. Actualiza la lista.", code="GROUP_CHANGED")
        if group.is_active == active:
            return GroupRead.model_validate(group)
        # No hay bajas en cascada. Las relaciones conservan su estado y su historial.
        old = group.is_active
        group.is_active = active
        db.add(AuditLog(
            user_id=administrator_id,
            action="UPDATE",
            entity_type="Group",
            entity_id=group.id,
            created_at=datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%fZ"),
            old_values={"is_active": old},
            new_values={"is_active": active},
        ))
        result = GroupRead.model_validate(group)
        db.commit()
        return result


def delete_empty_group(group_id: int, administrator_id: int) -> None:
    """Elimina un grupo sin vínculos y audita la operación en la misma transacción."""
    with SessionLocal.begin() as db:
        db.connection().exec_driver_sql("BEGIN IMMEDIATE")
        group = db.get(Group, group_id)
        if group is None:
            raise GroupNotFoundError("El grupo no existe.", code="GROUP_NOT_FOUND")

        previous = {
            "name": group.name,
            "academic_year": group.academic_year,
            "is_active": group.is_active,
        }
        try:
            deleted_id = db.scalar(
                delete(Group)
                .where(Group.id == group_id, GROUP_CAN_BE_DELETED)
                .returning(Group.id)
            )
        except IntegrityError as exc:
            raise GroupConflictError("La base de datos ha rechazado el borrado del grupo.", code="GROUP_DELETE_REJECTED") from exc

        if deleted_id is None:
            raise GroupConflictError(
                "El grupo tiene matrículas o asignaciones docentes. Puedes desactivarlo.", code="GROUP_HAS_DEPENDENCIES"
            )

        db.add(AuditLog(
            user_id=administrator_id,
            action="UPDATE",
            entity_type="Group",
            entity_id=group_id,
            created_at=datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%fZ"),
            old_values=previous,
            new_values={"deleted": True},
        ))
