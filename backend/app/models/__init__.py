"""Modelo SQLAlchemy. Tablas, relaciones y restricciones que SQLAlchemy registra en los metadatos de la base declarativa.

Ref: TFG_JOSE_BLANCO-pec2-v4.pdf | Sec. 2.6, 2.7 | Anexo III | RNF12"""


from app.models.user import User
from app.models.student import Student
from app.models.group import Group
from app.models.enrollment import Enrollment
from app.models.teaching_assignment import TeachingAssignment
from app.models.karma_behavior import KarmaBehavior
from app.models.karma_transaction import KarmaTransaction
from app.models.karma_level import KarmaLevel
from app.models.system_settings import SystemSettings
from app.models.audit_log import AuditLog
from .user_session import UserSession

__all__ = [
    "User",
    "Student",
    "Group",
    "Enrollment",
    "TeachingAssignment",
    "KarmaBehavior",
    "KarmaTransaction",
    "KarmaLevel",
    "SystemSettings",
    "AuditLog",
]
