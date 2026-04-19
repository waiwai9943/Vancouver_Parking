from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from sqlalchemy.event import listen
import os

# SQLite database path strictly pinned to the project root
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.abspath(os.path.join(BASE_DIR, '..'))
DB_PATH = os.path.join(PROJECT_ROOT, 'parking.db').replace('\\', '/')
DATABASE_URL = f"sqlite:///{DB_PATH}"

# Create engine. We must enable connection loading SpatiaLite extension for SQLite
engine = create_engine(
    DATABASE_URL, connect_args={"check_same_thread": False}
)

def load_spatialite(dbapi_conn, connection_record):
    dbapi_conn.enable_load_extension(True)
    # Finding the mod_spatialite library path on Windows in a conda env
    # Typically it's in Library/bin/mod_spatialite.dll
    try:
        dbapi_conn.load_extension('mod_spatialite')
    except Exception as e:
        print(f"Warning: Could not load mod_spatialite: {e}")

listen(engine, 'connect', load_spatialite)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

# Dependency for FastAPI
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
