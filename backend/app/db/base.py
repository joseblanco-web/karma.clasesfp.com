"""Base declarativa común de los modelos SQLAlchemy.

Ref: TFG_JOSE_BLANCO-pec2-v4.pdf | Sec. 2.6, 2.7 | RNF12"""


from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    """Registro declarativo común utilizado por los modelos y los metadatos de Alembic."""
    pass
