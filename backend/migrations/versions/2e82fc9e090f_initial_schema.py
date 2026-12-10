"""Creación del esquema relacional inicial y sus restricciones.

Esquema inicial.

ID de revisión: 2e82fc9e090f
Revisa:
Fecha de creación: 2026-10-20 17:02:45.132872

Ref: TFG_JOSE_BLANCO-pec2-v4.pdf | Sec. 2.6, 2.7 | Anexo III | RNF15"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# Identificadores de revisión que utiliza Alembic.
revision: str = '2e82fc9e090f'
down_revision: Union[str, Sequence[str], None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None



# Protecciones específicas de SQLite que Alembic no genera automáticamente.
# Importante: los servicios de Python deben seguir validando los UUID v4, las marcas de tiempo en UTC,
# los periodos del curso académico de Europe/Madrid y la autorización, y registrar la auditoría en la misma transacción.
TRIGGERS = {
    'trg_user_no_delete': """CREATE TRIGGER "trg_user_no_delete"
BEFORE DELETE ON "user"
FOR EACH ROW
BEGIN
    SELECT RAISE(ABORT, 'user: physical deletion prohibited');
END""",

    'trg_student_no_delete': """CREATE TRIGGER "trg_student_no_delete"
BEFORE DELETE ON "student"
FOR EACH ROW
BEGIN
    SELECT RAISE(ABORT, 'student: physical deletion prohibited');
END""",

    'trg_group_no_delete': """CREATE TRIGGER "trg_group_no_delete"
BEFORE DELETE ON "group"
FOR EACH ROW
BEGIN
    SELECT RAISE(ABORT, 'group: physical deletion prohibited');
END""",

    'trg_enrollment_no_delete': """CREATE TRIGGER "trg_enrollment_no_delete"
BEFORE DELETE ON "enrollment"
FOR EACH ROW
BEGIN
    SELECT RAISE(ABORT, 'enrollment: physical deletion prohibited');
END""",

    'trg_teaching_assignment_no_delete': """CREATE TRIGGER "trg_teaching_assignment_no_delete"
BEFORE DELETE ON "teaching_assignment"
FOR EACH ROW
BEGIN
    SELECT RAISE(ABORT, 'teaching_assignment: physical deletion prohibited');
END""",

    'trg_karma_behavior_no_delete': """CREATE TRIGGER "trg_karma_behavior_no_delete"
BEFORE DELETE ON "karma_behavior"
FOR EACH ROW
BEGIN
    SELECT RAISE(ABORT, 'karma_behavior: physical deletion prohibited');
END""",

    'trg_karma_transaction_no_delete': """CREATE TRIGGER "trg_karma_transaction_no_delete"
BEFORE DELETE ON "karma_transaction"
FOR EACH ROW
BEGIN
    SELECT RAISE(ABORT, 'karma_transaction: physical deletion prohibited');
END""",

    'trg_karma_level_no_delete': """CREATE TRIGGER "trg_karma_level_no_delete"
BEFORE DELETE ON "karma_level"
FOR EACH ROW
BEGIN
    SELECT RAISE(ABORT, 'karma_level: physical deletion prohibited');
END""",

    'trg_system_settings_no_delete': """CREATE TRIGGER "trg_system_settings_no_delete"
BEFORE DELETE ON "system_settings"
FOR EACH ROW
BEGIN
    SELECT RAISE(ABORT, 'system_settings: physical deletion prohibited');
END""",

    'trg_audit_log_no_delete': """CREATE TRIGGER "trg_audit_log_no_delete"
BEFORE DELETE ON "audit_log"
FOR EACH ROW
BEGIN
    SELECT RAISE(ABORT, 'audit_log: physical deletion prohibited');
END""",

    'trg_audit_log_no_update': """CREATE TRIGGER "trg_audit_log_no_update"
BEFORE UPDATE ON "audit_log"
FOR EACH ROW
BEGIN
    SELECT RAISE(ABORT, 'AuditLog is append-only');
END""",

    'trg_student_user_role_insert': """CREATE TRIGGER "trg_student_user_role_insert"
BEFORE INSERT ON "student"
FOR EACH ROW
WHEN NEW.user_id IS NOT NULL AND NOT EXISTS (SELECT 1 FROM "user" u WHERE u.id = NEW.user_id AND u.role = 'STUDENT')
BEGIN
    SELECT RAISE(ABORT, 'Student account must have role STUDENT');
END""",

    'trg_student_user_role_update': """CREATE TRIGGER "trg_student_user_role_update"
BEFORE UPDATE OF user_id ON "student"
FOR EACH ROW
WHEN NEW.user_id IS NOT NULL AND NOT EXISTS (SELECT 1 FROM "user" u WHERE u.id = NEW.user_id AND u.role = 'STUDENT')
BEGIN
    SELECT RAISE(ABORT, 'Student account must have role STUDENT');
END""",

    'trg_user_role_link_integrity': """CREATE TRIGGER "trg_user_role_link_integrity"
BEFORE UPDATE OF role ON "user"
FOR EACH ROW
WHEN NEW.role IS NOT OLD.role AND ((NEW.role <> 'STUDENT' AND EXISTS (SELECT 1 FROM student s WHERE s.user_id = OLD.id)) OR (NEW.role <> 'TEACHER' AND (EXISTS (SELECT 1 FROM teaching_assignment t WHERE t.teacher_user_id = OLD.id) OR EXISTS (SELECT 1 FROM karma_transaction k WHERE k.registered_by_user_id = OLD.id OR k.cancelled_by_user_id = OLD.id))))
BEGIN
    SELECT RAISE(ABORT, 'User role incompatible with existing links');
END""",

    'trg_group_allowed_year_insert': """CREATE TRIGGER "trg_group_allowed_year_insert"
BEFORE INSERT ON "group"
FOR EACH ROW
WHEN NOT EXISTS (SELECT 1 FROM system_settings s WHERE NEW.academic_year = s.current_academic_year OR CAST(substr(NEW.academic_year, 1, 4) AS INTEGER) = CAST(substr(s.current_academic_year, 1, 4) AS INTEGER) + 1)
BEGIN
    SELECT RAISE(ABORT, 'Group year must be current or next academic year');
END""",

    'trg_group_immutable_year': """CREATE TRIGGER "trg_group_immutable_year"
BEFORE UPDATE ON "group"
FOR EACH ROW
WHEN NEW.id IS NOT OLD.id OR NEW.academic_year IS NOT OLD.academic_year OR (NEW.name IS NOT OLD.name AND NOT EXISTS (SELECT 1 FROM system_settings s WHERE s.current_academic_year = OLD.academic_year))
BEGIN
    SELECT RAISE(ABORT, 'Group year/id immutable and historical groups read-only');
END""",

    'trg_enrollment_insert_policy': """CREATE TRIGGER "trg_enrollment_insert_policy"
BEFORE INSERT ON "enrollment"
FOR EACH ROW
WHEN NOT EXISTS (SELECT 1 FROM system_settings s JOIN "group" g ON g.id = NEW.group_id WHERE g.academic_year = s.current_academic_year AND NEW.initial_karma = s.initial_karma)
BEGIN
    SELECT RAISE(ABORT, 'Enrollment requires current year and configured initial karma');
END""",

    'trg_enrollment_one_active_insert': """CREATE TRIGGER "trg_enrollment_one_active_insert"
BEFORE INSERT ON "enrollment"
FOR EACH ROW
WHEN NEW.is_active = 1 AND EXISTS (
    SELECT 1 FROM enrollment e
    JOIN "group" other_group ON other_group.id = e.group_id
    JOIN "group" new_group ON new_group.id = NEW.group_id
    WHERE e.student_id = NEW.student_id
      AND e.is_active = 1
      AND other_group.academic_year = new_group.academic_year
      
)
BEGIN
    SELECT RAISE(ABORT, 'Student already has an active enrollment this academic year');
END""",

    'trg_enrollment_one_active_update': """CREATE TRIGGER "trg_enrollment_one_active_update"
BEFORE UPDATE OF is_active ON "enrollment"
FOR EACH ROW
WHEN NEW.is_active = 1 AND EXISTS (
    SELECT 1 FROM enrollment e
    JOIN "group" other_group ON other_group.id = e.group_id
    JOIN "group" new_group ON new_group.id = NEW.group_id
    WHERE e.student_id = NEW.student_id
      AND e.is_active = 1
      AND other_group.academic_year = new_group.academic_year
      AND e.id <> OLD.id
)
BEGIN
    SELECT RAISE(ABORT, 'Student already has an active enrollment this academic year');
END""",

    'trg_enrollment_immutable': """CREATE TRIGGER "trg_enrollment_immutable"
BEFORE UPDATE ON "enrollment"
FOR EACH ROW
WHEN NEW.id IS NOT OLD.id OR NEW.student_id IS NOT OLD.student_id OR NEW.group_id IS NOT OLD.group_id OR NEW.initial_karma IS NOT OLD.initial_karma OR ((NEW.alias IS NOT OLD.alias OR NEW.is_active IS NOT OLD.is_active) AND NOT EXISTS (SELECT 1 FROM "group" g JOIN system_settings s ON g.academic_year = s.current_academic_year WHERE g.id = OLD.group_id))
BEGIN
    SELECT RAISE(ABORT, 'Enrollment identity/initial karma immutable; historical enrollment read-only');
END""",

    'trg_assignment_role_insert': """CREATE TRIGGER "trg_assignment_role_insert"
BEFORE INSERT ON "teaching_assignment"
FOR EACH ROW
WHEN NOT EXISTS (SELECT 1 FROM "user" u WHERE u.id = NEW.teacher_user_id AND u.role = 'TEACHER') OR NOT EXISTS (SELECT 1 FROM "group" g JOIN system_settings s ON g.academic_year IN (s.current_academic_year, printf('%04d-%04d', CAST(substr(s.current_academic_year,1,4) AS INTEGER)+1, CAST(substr(s.current_academic_year,6,4) AS INTEGER)+1)) WHERE g.id = NEW.group_id)
BEGIN
    SELECT RAISE(ABORT, 'Teaching assignment requires TEACHER and current/next year');
END""",

    'trg_assignment_immutable': """CREATE TRIGGER "trg_assignment_immutable"
BEFORE UPDATE ON "teaching_assignment"
FOR EACH ROW
WHEN NEW.id IS NOT OLD.id OR NEW.teacher_user_id IS NOT OLD.teacher_user_id OR NEW.group_id IS NOT OLD.group_id OR (NEW.is_active IS NOT OLD.is_active AND NOT EXISTS (SELECT 1 FROM "group" g JOIN system_settings s ON g.academic_year = s.current_academic_year WHERE g.id = OLD.group_id))
BEGIN
    SELECT RAISE(ABORT, 'Teaching assignment identity immutable; historical assignments read-only');
END""",

    'trg_karma_behavior_type_immutable': """CREATE TRIGGER "trg_karma_behavior_type_immutable"
BEFORE UPDATE OF type ON "karma_behavior"
FOR EACH ROW
WHEN NEW.type IS NOT OLD.type AND EXISTS (SELECT 1 FROM karma_transaction kt WHERE kt.behavior_id = OLD.id)
BEGIN
    SELECT RAISE(ABORT, 'Cannot change behavior type with transactions');
END""",

    'trg_settings_immutable_id_year': """CREATE TRIGGER "trg_settings_immutable_id_year"
BEFORE UPDATE ON "system_settings"
FOR EACH ROW
WHEN NEW.id IS NOT OLD.id OR (NEW.current_academic_year IS NOT OLD.current_academic_year AND CAST(substr(NEW.current_academic_year, 1, 4) AS INTEGER) <> CAST(substr(OLD.current_academic_year, 1, 4) AS INTEGER) + 1)
BEGIN
    SELECT RAISE(ABORT, 'Settings id immutable; academic year may advance only one year');
END""",

    'trg_tx_insert_valid': """CREATE TRIGGER "trg_tx_insert_valid"
BEFORE INSERT ON "karma_transaction"
FOR EACH ROW
WHEN NEW.is_cancelled <> 0 OR NOT EXISTS (SELECT 1 FROM karma_behavior b WHERE b.id = NEW.behavior_id AND b.is_active = 1 AND b.name COLLATE BINARY = NEW.behavior_name_applied AND b.points = NEW.points_applied) OR NOT EXISTS (SELECT 1 FROM enrollment e JOIN "group" g ON g.id = e.group_id JOIN system_settings s ON s.current_academic_year = g.academic_year JOIN teaching_assignment ta ON ta.group_id = g.id AND ta.teacher_user_id = NEW.registered_by_user_id JOIN "user" u ON u.id = ta.teacher_user_id WHERE e.id = NEW.enrollment_id AND e.is_active = 1 AND ta.is_active = 1 AND u.role = 'TEACHER' AND u.is_active = 1) OR NEW.occurred_at > NEW.created_at OR length(NEW.occurred_at) <> 27 OR length(NEW.created_at) <> 27 OR substr(NEW.occurred_at, 11, 1) <> 'T' OR substr(NEW.created_at, 11, 1) <> 'T' OR substr(NEW.occurred_at, 20, 1) <> '.' OR substr(NEW.created_at, 20, 1) <> '.' OR substr(NEW.occurred_at, 27, 1) <> 'Z' OR substr(NEW.created_at, 27, 1) <> 'Z'
BEGIN
    SELECT RAISE(ABORT, 'Invalid karma transaction: policy, snapshot, teacher or time');
END""",

    'trg_tx_original_immutable': """CREATE TRIGGER "trg_tx_original_immutable"
BEFORE UPDATE ON "karma_transaction"
FOR EACH ROW
WHEN NEW.id IS NOT OLD.id OR NEW.enrollment_id IS NOT OLD.enrollment_id OR NEW.behavior_id IS NOT OLD.behavior_id OR NEW.registered_by_user_id IS NOT OLD.registered_by_user_id OR NEW.behavior_name_applied IS NOT OLD.behavior_name_applied OR NEW.points_applied IS NOT OLD.points_applied OR NEW.occurred_at IS NOT OLD.occurred_at OR NEW.created_at IS NOT OLD.created_at OR NEW.observation IS NOT OLD.observation OR NEW.idempotency_key IS NOT OLD.idempotency_key
BEGIN
    SELECT RAISE(ABORT, 'Original karma transaction fields are immutable');
END""",

    'trg_tx_cancel_once': """CREATE TRIGGER "trg_tx_cancel_once"
BEFORE UPDATE ON "karma_transaction"
FOR EACH ROW
WHEN OLD.is_cancelled <> 0 OR NEW.is_cancelled <> 1 OR NOT EXISTS (SELECT 1 FROM enrollment e JOIN "group" g ON g.id = e.group_id JOIN system_settings s ON s.current_academic_year = g.academic_year JOIN teaching_assignment ta ON ta.group_id = g.id AND ta.teacher_user_id = NEW.cancelled_by_user_id JOIN "user" u ON u.id = ta.teacher_user_id WHERE e.id = OLD.enrollment_id AND ta.is_active = 1 AND u.role = 'TEACHER' AND u.is_active = 1) OR NEW.cancelled_at < OLD.created_at OR length(NEW.cancelled_at) <> 27 OR substr(NEW.cancelled_at, 11, 1) <> 'T' OR substr(NEW.cancelled_at, 20, 1) <> '.' OR substr(NEW.cancelled_at, 27, 1) <> 'Z'
BEGIN
    SELECT RAISE(ABORT, 'Invalid or repeated karma transaction cancellation');
END""",

}

def upgrade() -> None:
    """Upgrade schema."""
    # ### Comandos generados automáticamente por Alembic. Ajústalos según sea necesario. ###
    op.create_table('group',
    sa.Column('id', sa.Integer(), nullable=False),
    sa.Column('name', sa.String(length=100, collation='NOCASE'), nullable=False),
    sa.Column('academic_year', sa.String(length=9), nullable=False),
    sa.CheckConstraint("length(academic_year) = 9 AND academic_year GLOB '[0-9][0-9][0-9][0-9]-[0-9][0-9][0-9][0-9]' AND CAST(substr(academic_year, 6, 4) AS INTEGER) = CAST(substr(academic_year, 1, 4) AS INTEGER) + 1", name='ck_group_academic_year'),
    sa.CheckConstraint('length(name) > 0 AND name = upper(trim(name))', name='ck_group_name'),
    sa.PrimaryKeyConstraint('id'),
    sa.UniqueConstraint('name', 'academic_year', name='uq_group_name_year')
    )
    op.create_table('karma_behavior',
    sa.Column('id', sa.Integer(), nullable=False),
    sa.Column('name', sa.String(length=150, collation='NOCASE'), nullable=False),
    sa.Column('type', sa.String(length=8), nullable=False),
    sa.Column('points', sa.Integer(), nullable=False),
    sa.Column('is_active', sa.Boolean(), server_default=sa.text('1'), nullable=False),
    sa.CheckConstraint("(type = 'POSITIVE' AND points > 0) OR (type = 'NEGATIVE' AND points < 0)", name='ck_karma_behavior_points'),
    sa.CheckConstraint("type IN ('POSITIVE', 'NEGATIVE')", name='ck_karma_behavior_type'),
    sa.CheckConstraint('is_active IN (0, 1)', name='ck_karma_behavior_active'),
    sa.CheckConstraint('length(trim(name)) > 0 AND name = trim(name)', name='ck_karma_behavior_name'),
    sa.PrimaryKeyConstraint('id'),
    sa.UniqueConstraint('name')
    )
    op.create_table('karma_level',
    sa.Column('id', sa.Integer(), nullable=False),
    sa.Column('name', sa.String(length=100, collation='NOCASE'), nullable=False),
    sa.Column('description', sa.String(length=500), nullable=True),
    sa.Column('min_points', sa.Integer(), nullable=True),
    sa.Column('max_points', sa.Integer(), nullable=True),
    sa.Column('visual_indicator', sa.String(length=50), nullable=False),
    sa.Column('privileges', sa.String(length=1000), nullable=True),
    sa.CheckConstraint('description IS NULL OR (length(description) BETWEEN 1 AND 500 AND description = trim(description))', name='ck_karma_level_description'),
    sa.CheckConstraint('length(trim(name)) > 0 AND name = trim(name)', name='ck_karma_level_name'),
    sa.CheckConstraint('length(trim(visual_indicator)) > 0 AND visual_indicator = trim(visual_indicator)', name='ck_karma_level_indicator'),
    sa.CheckConstraint('min_points IS NULL OR max_points IS NULL OR min_points <= max_points', name='ck_karma_level_range'),
    sa.CheckConstraint('privileges IS NULL OR (length(privileges) BETWEEN 1 AND 1000 AND privileges = trim(privileges))', name='ck_karma_level_privileges'),
    sa.PrimaryKeyConstraint('id'),
    sa.UniqueConstraint('name')
    )
    op.create_table('system_settings',
    sa.Column('id', sa.Integer(), nullable=False),
    sa.Column('current_academic_year', sa.String(length=9), nullable=False),
    sa.Column('initial_karma', sa.Integer(), nullable=False),
    sa.Column('ranking_mode', sa.String(length=20), nullable=False),
    sa.CheckConstraint("length(current_academic_year) = 9 AND current_academic_year GLOB '[0-9][0-9][0-9][0-9]-[0-9][0-9][0-9][0-9]' AND CAST(substr(current_academic_year, 6, 4) AS INTEGER) = CAST(substr(current_academic_year, 1, 4) AS INTEGER) + 1", name='ck_system_settings_academic_year'),
    sa.CheckConstraint("ranking_mode IN ('NOMINAL', 'PSEUDONYMIZED', 'DISABLED')", name='ck_system_settings_ranking_mode'),
    sa.CheckConstraint('id = 1', name='ck_system_settings_singleton'),
    sa.CheckConstraint('initial_karma >= 0', name='ck_system_settings_initial_karma'),
    sa.PrimaryKeyConstraint('id')
    )
    op.create_table('user',
    sa.Column('id', sa.Integer(), nullable=False),
    sa.Column('email', sa.String(length=254, collation='NOCASE'), nullable=False),
    sa.Column('password_hash', sa.String(), nullable=False),
    sa.Column('role', sa.String(length=20), nullable=False),
    sa.Column('is_active', sa.Boolean(), server_default=sa.text('1'), nullable=False),
    sa.Column('must_change_password', sa.Boolean(), server_default=sa.text('1'), nullable=False),
    sa.Column('first_name', sa.String(length=100), nullable=True),
    sa.Column('last_name', sa.String(length=150), nullable=True),
    sa.Column('session_version', sa.Integer(), server_default=sa.text('1'), nullable=False),
    sa.CheckConstraint("role = 'STUDENT' OR (\n                first_name IS NOT NULL\n                AND length(trim(first_name)) > 0\n                AND last_name IS NOT NULL\n                AND length(trim(last_name)) > 0\n            )", name='ck_user_teacher_admin_names'),
    sa.CheckConstraint("role IN ('ADMINISTRATOR', 'TEACHER', 'STUDENT')", name='ck_user_role'),
    sa.CheckConstraint('length(email) > 0 AND email = lower(trim(email))', name='ck_user_email'),
    sa.CheckConstraint('is_active IN (0, 1)', name='ck_user_active'),
    sa.CheckConstraint('must_change_password IN (0, 1)', name='ck_user_must_change_password'),
    sa.CheckConstraint('session_version >= 1', name='ck_user_session_version'),
    sa.PrimaryKeyConstraint('id'),
    sa.UniqueConstraint('email')
    )
    op.create_table('audit_log',
    sa.Column('id', sa.Integer(), nullable=False),
    sa.Column('user_id', sa.Integer(), nullable=True),
    sa.Column('action', sa.String(length=30), nullable=False),
    sa.Column('entity_type', sa.String(length=50), nullable=False),
    sa.Column('entity_id', sa.Integer(), nullable=True),
    sa.Column('created_at', sa.String(length=27), nullable=False),
    sa.Column('old_values', sa.JSON(none_as_null=True), nullable=True),
    sa.Column('new_values', sa.JSON(none_as_null=True), nullable=True),
    sa.CheckConstraint("(action = 'CREATE' AND old_values IS NULL AND new_values IS NOT NULL) OR (action IN ('UPDATE', 'ACTIVATE', 'DEACTIVATE', 'CANCEL', 'ACADEMIC_YEAR_ADVANCE') AND old_values IS NOT NULL AND new_values IS NOT NULL) OR (action IN ('BACKUP_SUCCESS', 'BACKUP_FAILURE') AND old_values IS NULL) OR (action IN ('RESTORE', 'MIGRATION'))", name='ck_audit_log_values_by_action'),
    sa.CheckConstraint("(entity_type = 'SYSTEM' AND entity_id IS NULL) OR (entity_type <> 'SYSTEM' AND entity_id IS NOT NULL AND entity_id > 0)", name='ck_audit_log_entity_id'),
    sa.CheckConstraint("action IN ('CREATE', 'UPDATE', 'ACTIVATE', 'DEACTIVATE', 'CANCEL', 'ACADEMIC_YEAR_ADVANCE', 'BACKUP_SUCCESS', 'BACKUP_FAILURE', 'RESTORE', 'MIGRATION')", name='ck_audit_log_action'),
    sa.CheckConstraint("entity_type IN ('User', 'Student', 'Group', 'Enrollment', 'TeachingAssignment', 'KarmaBehavior', 'KarmaTransaction', 'KarmaLevel', 'SystemSettings', 'AuditLog', 'SYSTEM')", name='ck_audit_log_entity_type'),
    sa.CheckConstraint("length(created_at) = 27 AND substr(created_at, 11, 1) = 'T' AND substr(created_at, 20, 1) = '.' AND substr(created_at, 27, 1) = 'Z'", name='ck_audit_log_created_at'),
    sa.CheckConstraint("new_values IS NULL OR (json_valid(new_values) AND json_type(new_values) = 'object')", name='ck_audit_log_new_values'),
    sa.CheckConstraint("old_values IS NULL OR (json_valid(old_values) AND json_type(old_values) = 'object')", name='ck_audit_log_old_values'),
    sa.CheckConstraint("user_id IS NOT NULL OR (entity_type = 'SYSTEM' AND action IN ('BACKUP_SUCCESS', 'BACKUP_FAILURE', 'RESTORE', 'MIGRATION'))", name='ck_audit_log_user'),
    sa.ForeignKeyConstraint(['user_id'], ['user.id'], ondelete='RESTRICT'),
    sa.PrimaryKeyConstraint('id')
    )
    op.create_table('student',
    sa.Column('id', sa.Integer(), nullable=False),
    sa.Column('first_name', sa.String(length=100), nullable=False),
    sa.Column('last_name', sa.String(length=150), nullable=False),
    sa.Column('nia', sa.String(length=30), nullable=True),
    sa.Column('user_id', sa.Integer(), nullable=True),
    sa.CheckConstraint('length(trim(first_name)) > 0 AND first_name = trim(first_name)', name='ck_student_first_name'),
    sa.CheckConstraint('length(trim(last_name)) > 0 AND last_name = trim(last_name)', name='ck_student_last_name'),
    sa.CheckConstraint('nia IS NULL OR (length(trim(nia)) > 0 AND nia = trim(nia))', name='ck_student_nia'),
    sa.ForeignKeyConstraint(['user_id'], ['user.id'], ondelete='RESTRICT'),
    sa.PrimaryKeyConstraint('id'),
    sa.UniqueConstraint('nia'),
    sa.UniqueConstraint('user_id')
    )
    op.create_table('teaching_assignment',
    sa.Column('id', sa.Integer(), nullable=False),
    sa.Column('teacher_user_id', sa.Integer(), nullable=False),
    sa.Column('group_id', sa.Integer(), nullable=False),
    sa.Column('is_active', sa.Boolean(), server_default=sa.text('1'), nullable=False),
    sa.CheckConstraint('is_active IN (0, 1)', name='ck_teaching_assignment_active'),
    sa.ForeignKeyConstraint(['group_id'], ['group.id'], ondelete='RESTRICT'),
    sa.ForeignKeyConstraint(['teacher_user_id'], ['user.id'], ondelete='RESTRICT'),
    sa.PrimaryKeyConstraint('id'),
    sa.UniqueConstraint('teacher_user_id', 'group_id', name='uq_teaching_assignment_teacher_group')
    )
    op.create_table('enrollment',
    sa.Column('id', sa.Integer(), nullable=False),
    sa.Column('student_id', sa.Integer(), nullable=False),
    sa.Column('group_id', sa.Integer(), nullable=False),
    sa.Column('alias', sa.String(length=20, collation='NOCASE'), nullable=False),
    sa.Column('initial_karma', sa.Integer(), nullable=False),
    sa.Column('is_active', sa.Boolean(), server_default=sa.text('1'), nullable=False),
    sa.CheckConstraint("length(alias) BETWEEN 3 AND 20 AND alias NOT GLOB '*[^0-9A-Za-z]*'", name='ck_enrollment_alias'),
    sa.CheckConstraint('initial_karma >= 0', name='ck_enrollment_initial_karma'),
    sa.CheckConstraint('is_active IN (0, 1)', name='ck_enrollment_active'),
    sa.ForeignKeyConstraint(['group_id'], ['group.id'], ondelete='RESTRICT'),
    sa.ForeignKeyConstraint(['student_id'], ['student.id'], ondelete='RESTRICT'),
    sa.PrimaryKeyConstraint('id'),
    sa.UniqueConstraint('group_id', 'alias', name='uq_enrollment_group_alias'),
    sa.UniqueConstraint('student_id', 'group_id', name='uq_enrollment_student_group')
    )
    op.create_table('karma_transaction',
    sa.Column('id', sa.Integer(), nullable=False),
    sa.Column('enrollment_id', sa.Integer(), nullable=False),
    sa.Column('behavior_id', sa.Integer(), nullable=False),
    sa.Column('registered_by_user_id', sa.Integer(), nullable=False),
    sa.Column('behavior_name_applied', sa.String(length=150), nullable=False),
    sa.Column('points_applied', sa.Integer(), nullable=False),
    sa.Column('occurred_at', sa.String(length=27), nullable=False),
    sa.Column('created_at', sa.String(length=27), nullable=False),
    sa.Column('observation', sa.String(length=500), nullable=True),
    sa.Column('is_cancelled', sa.Boolean(), server_default=sa.text('0'), nullable=False),
    sa.Column('cancelled_by_user_id', sa.Integer(), nullable=True),
    sa.Column('cancelled_at', sa.String(length=27), nullable=True),
    sa.Column('cancellation_reason', sa.String(length=500), nullable=True),
    sa.Column('idempotency_key', sa.String(length=36), nullable=False),
    sa.CheckConstraint('(is_cancelled = 0 AND cancelled_by_user_id IS NULL AND cancelled_at IS NULL AND cancellation_reason IS NULL) OR (is_cancelled = 1 AND cancelled_by_user_id IS NOT NULL AND cancelled_at IS NOT NULL AND cancellation_reason IS NOT NULL AND length(cancellation_reason) BETWEEN 10 AND 500 AND cancellation_reason = trim(cancellation_reason))', name='ck_transaction_cancellation_data'),
    sa.CheckConstraint('is_cancelled IN (0, 1)', name='ck_transaction_cancelled'),
    sa.CheckConstraint('length(idempotency_key) = 36', name='ck_transaction_idempotency_length'),
    sa.CheckConstraint('length(trim(behavior_name_applied)) > 0 AND behavior_name_applied = trim(behavior_name_applied)', name='ck_transaction_behavior_name'),
    sa.CheckConstraint('observation IS NULL OR (length(observation) BETWEEN 1 AND 500 AND observation = trim(observation))', name='ck_transaction_observation'),
    sa.CheckConstraint('points_applied <> 0', name='ck_transaction_points'),
    sa.ForeignKeyConstraint(['behavior_id'], ['karma_behavior.id'], ondelete='RESTRICT'),
    sa.ForeignKeyConstraint(['cancelled_by_user_id'], ['user.id'], ondelete='RESTRICT'),
    sa.ForeignKeyConstraint(['enrollment_id'], ['enrollment.id'], ondelete='RESTRICT'),
    sa.ForeignKeyConstraint(['registered_by_user_id'], ['user.id'], ondelete='RESTRICT'),
    sa.PrimaryKeyConstraint('id'),
    sa.UniqueConstraint('idempotency_key')
    )

    # Índices explícitos que no están cubiertos por claves UNIQUE.
    op.create_index('ix_teaching_assignment_group_id', 'teaching_assignment', ['group_id'])
    op.create_index('ix_karma_transaction_enrollment_occurred', 'karma_transaction', ['enrollment_id', 'occurred_at'])
    op.create_index('ix_karma_transaction_behavior_id', 'karma_transaction', ['behavior_id'])
    op.create_index('ix_karma_transaction_registered_by', 'karma_transaction', ['registered_by_user_id'])
    op.create_index('ix_karma_transaction_cancelled_by', 'karma_transaction', ['cancelled_by_user_id'])
    op.create_index('ix_audit_log_user_id', 'audit_log', ['user_id'])
    op.create_index('ix_audit_log_created_at', 'audit_log', ['created_at'])
    op.create_index('ix_audit_log_entity', 'audit_log', ['entity_type', 'entity_id'])

    # Reglas históricas de integridad mediante disparadores de SQLite.
    op.execute(TRIGGERS['trg_user_no_delete'])
    op.execute(TRIGGERS['trg_student_no_delete'])
    op.execute(TRIGGERS['trg_group_no_delete'])
    op.execute(TRIGGERS['trg_enrollment_no_delete'])
    op.execute(TRIGGERS['trg_teaching_assignment_no_delete'])
    op.execute(TRIGGERS['trg_karma_behavior_no_delete'])
    op.execute(TRIGGERS['trg_karma_transaction_no_delete'])
    op.execute(TRIGGERS['trg_karma_level_no_delete'])
    op.execute(TRIGGERS['trg_system_settings_no_delete'])
    op.execute(TRIGGERS['trg_audit_log_no_delete'])
    op.execute(TRIGGERS['trg_audit_log_no_update'])
    op.execute(TRIGGERS['trg_student_user_role_insert'])
    op.execute(TRIGGERS['trg_student_user_role_update'])
    op.execute(TRIGGERS['trg_user_role_link_integrity'])
    op.execute(TRIGGERS['trg_group_allowed_year_insert'])
    op.execute(TRIGGERS['trg_group_immutable_year'])
    op.execute(TRIGGERS['trg_enrollment_insert_policy'])
    op.execute(TRIGGERS['trg_enrollment_one_active_insert'])
    op.execute(TRIGGERS['trg_enrollment_one_active_update'])
    op.execute(TRIGGERS['trg_enrollment_immutable'])
    op.execute(TRIGGERS['trg_assignment_role_insert'])
    op.execute(TRIGGERS['trg_assignment_immutable'])
    op.execute(TRIGGERS['trg_karma_behavior_type_immutable'])
    op.execute(TRIGGERS['trg_settings_immutable_id_year'])
    op.execute(TRIGGERS['trg_tx_insert_valid'])
    op.execute(TRIGGERS['trg_tx_original_immutable'])
    op.execute(TRIGGERS['trg_tx_cancel_once'])

    # ### Fin de los comandos de Alembic ###


def downgrade() -> None:
    """Downgrade schema."""
    # Retirar los disparadores y los índices antes de eliminar las tablas.
    op.execute("DROP TRIGGER IF EXISTS \"trg_tx_cancel_once\"")
    op.execute("DROP TRIGGER IF EXISTS \"trg_tx_original_immutable\"")
    op.execute("DROP TRIGGER IF EXISTS \"trg_tx_insert_valid\"")
    op.execute("DROP TRIGGER IF EXISTS \"trg_settings_immutable_id_year\"")
    op.execute("DROP TRIGGER IF EXISTS \"trg_karma_behavior_type_immutable\"")
    op.execute("DROP TRIGGER IF EXISTS \"trg_assignment_immutable\"")
    op.execute("DROP TRIGGER IF EXISTS \"trg_assignment_role_insert\"")
    op.execute("DROP TRIGGER IF EXISTS \"trg_enrollment_immutable\"")
    op.execute("DROP TRIGGER IF EXISTS \"trg_enrollment_one_active_update\"")
    op.execute("DROP TRIGGER IF EXISTS \"trg_enrollment_one_active_insert\"")
    op.execute("DROP TRIGGER IF EXISTS \"trg_enrollment_insert_policy\"")
    op.execute("DROP TRIGGER IF EXISTS \"trg_group_immutable_year\"")
    op.execute("DROP TRIGGER IF EXISTS \"trg_group_allowed_year_insert\"")
    op.execute("DROP TRIGGER IF EXISTS \"trg_user_role_link_integrity\"")
    op.execute("DROP TRIGGER IF EXISTS \"trg_student_user_role_update\"")
    op.execute("DROP TRIGGER IF EXISTS \"trg_student_user_role_insert\"")
    op.execute("DROP TRIGGER IF EXISTS \"trg_audit_log_no_update\"")
    op.execute("DROP TRIGGER IF EXISTS \"trg_audit_log_no_delete\"")
    op.execute("DROP TRIGGER IF EXISTS \"trg_system_settings_no_delete\"")
    op.execute("DROP TRIGGER IF EXISTS \"trg_karma_level_no_delete\"")
    op.execute("DROP TRIGGER IF EXISTS \"trg_karma_transaction_no_delete\"")
    op.execute("DROP TRIGGER IF EXISTS \"trg_karma_behavior_no_delete\"")
    op.execute("DROP TRIGGER IF EXISTS \"trg_teaching_assignment_no_delete\"")
    op.execute("DROP TRIGGER IF EXISTS \"trg_enrollment_no_delete\"")
    op.execute("DROP TRIGGER IF EXISTS \"trg_group_no_delete\"")
    op.execute("DROP TRIGGER IF EXISTS \"trg_student_no_delete\"")
    op.execute("DROP TRIGGER IF EXISTS \"trg_user_no_delete\"")
    op.drop_index('ix_audit_log_entity', table_name='audit_log')
    op.drop_index('ix_audit_log_created_at', table_name='audit_log')
    op.drop_index('ix_audit_log_user_id', table_name='audit_log')
    op.drop_index('ix_karma_transaction_cancelled_by', table_name='karma_transaction')
    op.drop_index('ix_karma_transaction_registered_by', table_name='karma_transaction')
    op.drop_index('ix_karma_transaction_behavior_id', table_name='karma_transaction')
    op.drop_index('ix_karma_transaction_enrollment_occurred', table_name='karma_transaction')
    op.drop_index('ix_teaching_assignment_group_id', table_name='teaching_assignment')

    # ### Comandos generados automáticamente por Alembic. Ajústalos según sea necesario. ###
    op.drop_table('karma_transaction')
    op.drop_table('enrollment')
    op.drop_table('teaching_assignment')
    op.drop_table('student')
    op.drop_table('audit_log')
    op.drop_table('user')
    op.drop_table('system_settings')
    op.drop_table('karma_level')
    op.drop_table('karma_behavior')
    op.drop_table('group')
    # ### Fin de los comandos de Alembic ###
