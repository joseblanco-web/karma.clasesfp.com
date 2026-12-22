"""Permite borrar asignaciones docentes sin actividad histórica en el grupo."""

from alembic import op

revision = "91d2a6e5f703"
down_revision = "71e8a9f3c524"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute('DROP TRIGGER "trg_teaching_assignment_no_delete"')
    op.execute("""
        CREATE TRIGGER "trg_teaching_assignment_no_delete"
        BEFORE DELETE ON teaching_assignment
        FOR EACH ROW
        WHEN EXISTS (
            SELECT 1
            FROM karma_transaction AS movement
            JOIN enrollment ON enrollment.id = movement.enrollment_id
            WHERE enrollment.group_id = OLD.group_id
              AND (movement.registered_by_user_id = OLD.teacher_user_id
                   OR movement.cancelled_by_user_id = OLD.teacher_user_id)
        )
        BEGIN
            SELECT RAISE(ABORT, 'teaching_assignment: deletion prohibited while used');
        END
    """)


def downgrade() -> None:
    op.execute('DROP TRIGGER "trg_teaching_assignment_no_delete"')
    op.execute("""
        CREATE TRIGGER "trg_teaching_assignment_no_delete"
        BEFORE DELETE ON teaching_assignment
        FOR EACH ROW
        BEGIN
            SELECT RAISE(ABORT, 'teaching_assignment: physical deletion prohibited');
        END
    """)
