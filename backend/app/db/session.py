"""Motor SQLAlchemy, sesiones de trabajo y ajustes SQLite por conexión.

Ref: TFG_JOSE_BLANCO-pec2-v4.pdf | Sec. 2.6, 2.7 | RNF12, RNF15"""


from pathlib import Path

from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker


# Directorio del backend
BACKEND_DIR = Path(__file__).resolve().parents[2]

# Archivo de la base de datos
DB_PATH = BACKEND_DIR / "karma_fpgb.db"

# URL de conexión
# TODO(PEC2): para cumplir RNF12, leer la URL del entorno y aplicar connect_args
# y los PRAGMA solo a SQLite. Validar las migraciones y el registro de karma en PostgreSQL.
DATABASE_URL = f"sqlite:///{DB_PATH}"


# Motor de SQLAlchemy
engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False},
    pool_pre_ping=True,
)


# Configuración de cada conexión SQLite
@event.listens_for(engine, "connect")
def configure_sqlite(dbapi_connection, connection_record):
    """Activa las claves foráneas y fija una espera de cinco segundos para bloqueos en cada conexión DBAPI.

    Entrada: dbapi_connection, connection_record."""
    cursor = dbapi_connection.cursor()

    # TODO(PEC2): activar WAL al inicializar la base en disco (sec. 2.8, figura 8)
    # y comprobar journal_mode en una instalación limpia y después de reiniciar.
    cursor.execute("PRAGMA foreign_keys=ON")
    cursor.execute("PRAGMA busy_timeout=5000")

    cursor.close()


# Fábrica de sesiones
SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    expire_on_commit=False,
)
