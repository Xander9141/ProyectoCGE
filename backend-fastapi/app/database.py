# app/database.py

from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

# La URL de la base de datos (con la contraseña 'proyecto' y la BD 'cge_db'):
SQLALCHEMY_DATABASE_URL = "postgresql://postgres:proyecto@localhost:5432/cge_db"

# 1. Crear el Motor (Engine) de la Base de Datos
# El 'Engine' maneja la conexión con la base de datos física.
engine = create_engine(SQLALCHEMY_DATABASE_URL)

# 2. Crear la Sesión (SessionLocal)
# Las sesiones son la forma en que interactuamos con la BD (hacer consultas, insertar datos).
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# 3. Base Declarativa
# Esta clase Base es de la que heredarán todos nuestros modelos de tabla.
Base = declarative_base()

# Función de Dependencia para FastAPI
# Esta función abre una sesión para cada solicitud HTTP y la cierra al finalizar.
def get_db():
    db = SessionLocal()
    try:
        yield db  # Proporciona la conexión al endpoint que la necesite
    finally:
        db.close() # Cierra la conexión, liberando recursos