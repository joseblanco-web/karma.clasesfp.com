"""Permite el borrado de grupos sin matrículas ni asignaciones docentes."""

from alembic import op


revision = "71e8a9f3c524"
down_revision = "8a9b2c3d4e5f"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute('DROP TRIGGER "trg_group_no_delete"')
    op.execute("""
        CREATE TRIGGER "trg_group_no_delete"
        BEFORE DELETE ON "group"
        FOR EACH ROW
        WHEN EXISTS (SELECT 1 FROM enrollment WHERE group_id = OLD.id)
          OR EXISTS (SELECT 1 FROM teaching_assignment WHERE group_id = OLD.id)
        BEGIN
            SELECT RAISE(ABORT, 'group: deletion prohibited while linked');
        END
    """)


def downgrade() -> None:
    op.execute('DROP TRIGGER "trg_group_no_delete"')
    op.execute("""
        CREATE TRIGGER "trg_group_no_delete"
        BEFORE DELETE ON "group"
        FOR EACH ROW
        BEGIN
            SELECT RAISE(ABORT, 'group: physical deletion prohibited');
        END
    """)
