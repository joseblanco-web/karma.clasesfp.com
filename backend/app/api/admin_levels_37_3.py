"""Interfaz HTTP. Intervalos de nivel, límites inclusivos y privilegios aplicables al saldo vigente.

Operaciones CRUD de niveles que conservan el modelo y el historial de Karma.

Ref: TFG_JOSE_BLANCO-pec2-v4.pdf | Sec. 2.4, 2.8 | CU19, RF12, RF13, RF14, BR12, BR13, BR14"""
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.api.auth import check_request_origin
from app.api.dependencies import get_db, require_roles
from app.models import AuditLog, KarmaLevel, User
from app.db.session import SessionLocal
from app.services.karma_level_service import (
    KarmaLevelConfigurationError, validate_level_coverage,
)
from app.schemas.admin_levels_37_3 import (
    LevelValues, LevelRead, LevelUpdate, LevelIntervalsUpdate,
)

router = APIRouter(prefix='/api/admin/levels', tags=['Administración - Niveles'])


def snapshot(level: KarmaLevel) -> dict:
    """Devuelve los campos auditables del nivel antes de aplicar cambios.

    Entrada: level.
    Devuelve dict."""
    return {k: getattr(level, k) for k in
            ('id', 'name', 'description', 'min_points', 'max_points', 'visual_indicator', 'privileges')}


def utc_now() -> str:
    """Devuelve la hora UTC con microsegundos en el formato utilizado por SQLite.

    Devuelve str."""
    return datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%S.%fZ')


def add_log(db: Session, administrator_id: int, action: str, level_id: int,
            before: dict | None, after: dict | None) -> None:
    """Añade a la sesión el estado anterior y posterior del nivel. La operación que lo modifica confirma la transacción.

    Entrada: administrator_id, action, level_id, before, after."""
    db.add(AuditLog(user_id=administrator_id, action=action, entity_type='KarmaLevel',
                    entity_id=level_id, created_at=utc_now(),
                    old_values=before, new_values=after))


def check_no_overlap(db: Session, values: dict, exclude_id: int | None = None) -> None:
    """Compara los límites inclusivos con los niveles existentes, salvo exclude_id. Rechaza un intervalo invertido o solapado.

    Entrada: values, exclude_id."""
    a = values['min_points']
    b = values['max_points']
    if a is not None and b is not None and a > b:
        raise HTTPException(422, 'El mínimo no puede superar el máximo.')
    for other in db.scalars(select(KarmaLevel)).all():
        if other.id == exclude_id:
            continue
        # Los dos intervalos no pueden compartir ningún punto.
        if ((b is None or other.min_points is None or b >= other.min_points)
                and (other.max_points is None or a is None or a <= other.max_points)):
            raise HTTPException(409, f'El intervalo se solapa con el nivel «{other.name}».')


def get_one(db: Session, level_id: int) -> KarmaLevel:
    """Recupera el nivel por su identificador o responde con HTTP 404.

    Entrada: level_id.
    Devuelve KarmaLevel."""
    level = db.get(KarmaLevel, level_id)
    if level is None:
        raise HTTPException(404, 'Nivel no encontrado.')
    return level


def check_expected(level: KarmaLevel, expected: LevelRead) -> dict:
    """Compara la instantánea del cliente con el nivel vigente. Devuelve el estado previo o rechaza el cambio con HTTP 409.

    Entrada: level, expected.
    Devuelve dict."""
    before = snapshot(level)
    if before != expected.model_dump():
        raise HTTPException(409, 'El nivel ha cambiado. Actualiza la lista antes de continuar.')
    return before


@router.get('', summary="Listar niveles", response_model=list[LevelRead])
def list_levels(db: Session = Depends(get_db),
                admin: User = Depends(require_roles('ADMINISTRATOR'))):
    """Listar niveles."""
    return db.scalars(select(KarmaLevel).order_by(KarmaLevel.id)).all()


@router.get('/{level_id}', summary="Consultar un nivel", response_model=LevelRead)
def read_level(level_id: int, db: Session = Depends(get_db),
               admin: User = Depends(require_roles('ADMINISTRATOR'))):
    """Consultar un nivel.

    Entrada: level_id."""
    return get_one(db, level_id)


@router.post('', summary="Crear un nivel", response_model=LevelRead, status_code=status.HTTP_201_CREATED,
             dependencies=[Depends(check_request_origin)])
def create_level(data: LevelValues, db: Session = Depends(get_db),
                 admin: User = Depends(require_roles('ADMINISTRATOR'))):
    """Crear un nivel.

    Entrada: data.
    Confirma la transacción en esta operación."""
    values = data.model_dump()
    # BR12. Esta comprobación local descarta solapamientos; la edición conjunta valida la cobertura completa.
    check_no_overlap(db, values)
    level = KarmaLevel(**values)
    try:
        db.add(level)
        db.flush()
        add_log(db, admin.id, 'CREATE', level.id, None, snapshot(level))
        db.commit()
        db.refresh(level)
    except IntegrityError:
        db.rollback()
        raise HTTPException(409, 'Ya existe un nivel con ese nombre.') from None
    return level


@router.patch('/{level_id}', summary="Modificar un nivel", response_model=LevelRead,
              dependencies=[Depends(check_request_origin)])
def update_level(level_id: int, data: LevelUpdate, db: Session = Depends(get_db),
                 admin: User = Depends(require_roles('ADMINISTRATOR'))):
    """Modificar un nivel.

    Entrada: level_id, data.
    Confirma la transacción en esta operación."""
    level = get_one(db, level_id)
    before = check_expected(level, data.expected)
    if {'min_points', 'max_points'} & data.changes.model_fields_set:
        raise HTTPException(
            422,
            "Para modificar los límites, utiliza la edición conjunta de intervalos.",
        )
    values = {**before, **data.changes.model_dump(exclude_unset=True)}
    values.pop('id', None)
    validated = LevelValues.model_validate(values)
    values = validated.model_dump()
    check_no_overlap(db, values, level_id)
    if values == {key: value for key, value in before.items() if key != 'id'}:
        raise HTTPException(422, 'No hay cambios.')
    try:
        for key, value in values.items():
            setattr(level, key, value)
        db.flush()
        add_log(db, admin.id, 'UPDATE', level.id, before, snapshot(level))
        db.commit()
        db.refresh(level)
    except IntegrityError:
        db.rollback()
        raise HTTPException(409, 'Nombre de nivel duplicado.') from None
    return level



@router.put(
    '/intervals', summary="Actualizar los intervalos de todos los niveles",
    response_model=list[LevelRead],
    dependencies=[Depends(check_request_origin)],
)
def update_all_level_intervals(
    data: LevelIntervalsUpdate,
    admin: User = Depends(require_roles('ADMINISTRATOR')),
):
    """Reasigna límites adyacentes y permite incorporar nuevos niveles. BEGIN IMMEDIATE evita intercalar cambios concurrentes que parten de los mismos datos.

    Entrada: data.
    Confirma la transacción en esta operación."""
    try:
        with SessionLocal() as db:
            db.connection().exec_driver_sql("BEGIN IMMEDIATE")
            levels = db.scalars(select(KarmaLevel).order_by(KarmaLevel.id)).all()
            current = {level.id: level for level in levels}
            expected = {item.id: item for item in data.expected}
            changes = {item.id: item for item in data.changes}

            if (len(expected) != len(data.expected)
                    or len(changes) != len(data.changes)
                    or set(current) != set(expected)
                    or set(current) != set(changes)):
                raise HTTPException(
                    422,
                    "La operación debe incluir exactamente una vez cada nivel existente.",
                )

            for level in levels:
                previous = expected[level.id]
                if (level.min_points != previous.min_points
                        or level.max_points != previous.max_points):
                    raise HTTPException(
                        409,
                        "Otro usuario ha modificado los intervalos. Actualiza el catálogo.",
                    )

            before = {level.id: snapshot(level) for level in levels}
            for level in levels:
                updated = changes[level.id]
                level.min_points = updated.min_points
                level.max_points = updated.max_points

            new_levels = [KarmaLevel(**values.model_dump()) for values in data.additions]
            all_levels = levels + new_levels
            try:
                validate_level_coverage(all_levels)
            except KarmaLevelConfigurationError as exc:
                raise HTTPException(422, str(exc)) from None

            if not new_levels and all(snapshot(level) == before[level.id] for level in levels):
                raise HTTPException(422, "No hay cambios.")

            db.add_all(new_levels)
            db.flush()
            now = utc_now()
            for level in levels:
                after = snapshot(level)
                if after != before[level.id]:
                    db.add(AuditLog(
                        user_id=admin.id, action='UPDATE',
                        entity_type='KarmaLevel', entity_id=level.id,
                        created_at=now, old_values=before[level.id], new_values=after,
                    ))
            for level in new_levels:
                db.add(AuditLog(
                    user_id=admin.id, action='CREATE',
                    entity_type='KarmaLevel', entity_id=level.id,
                    created_at=now, old_values=None, new_values=snapshot(level),
                ))
            db.commit()
            return [LevelRead.model_validate(level) for level in all_levels]
    except IntegrityError:
        raise HTTPException(
            409,
            "La base de datos ha rechazado el cambio. Revisa los nombres y los intervalos.",
        ) from None
