from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.database import Base, engine
from app.models import cliente, medidor, lectura, boleta
from app.routers import clientes, medidores, lecturas, boletas


# -----------------
# 1. Configuración de la Aplicación
# -----------------

app = FastAPI(
    title="API Gestión CGE",
    version="1.0.0",
    description="Backend para la gestión de clientes, medidores, lecturas y boletas CGE."
)


# -----------------
# ✅ 2. Configuración CORS (NECESARIO PARA ANGULAR)
# -----------------

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],   # en producción cambiar por dominio real
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# -----------------
# 3. Crear tablas
# -----------------

Base.metadata.create_all(bind=engine)


# -----------------
# 4. Inclusión de Routers (Módulos REST)
# -----------------

# Rutas de Clientes (CRUD)
app.include_router(clientes.router, prefix="/api/clientes", tags=["Clientes"])

# Rutas de Medidores (CRUD)
app.include_router(medidores.router, prefix="/api/medidores", tags=["Medidores"])

# Rutas de Lecturas (Registro y Lógica)
app.include_router(lecturas.router, prefix="/api/lecturas", tags=["Lecturas"])

# Rutas de Boletas (Cálculo, PDF, envío correo)
app.include_router(boletas.router, prefix="/api/boletas", tags=["Boletas"])


# -----------------
# 5. Endpoint Raíz
# -----------------

@app.get("/")
def read_root():
    return {"message": "API CGE funcionando correctamente."}
