from pydantic import BaseModel, Field
from typing import Optional
import datetime
import uuid

# --- 1. Base Schema (Atributos compartidos) ---
class LecturaBase(BaseModel):
    # Campos que el usuario o el sistema ingresan
    id_medidor: uuid.UUID
    anio: int = Field(..., ge=2000, description="Año de la lectura (YYYY).")
    mes: int = Field(..., ge=1, le=12, description="Mes de la lectura (1-12).")
    lectura_kwh: int = Field(..., ge=0, description="Valor absoluto de la lectura actual del medidor (entero >= 0).")
    observacion: Optional[str] = None

# --- 2. Create Schema (POST) ---
class LecturaCreate(LecturaBase):
    # Hereda todos los campos de LecturaBase
    pass

# --- 3. Read Schema (Response/GET) ---
class LecturaRead(LecturaBase):
    id_lectura: uuid.UUID
    # Campo de Lógica de Negocio: Consumo calculado por el backend
    # Nota: Aunque se calcula en el router, debe estar en el esquema de lectura.
    kwh_consumidos: int = Field(..., ge=0, description="Consumo calculado (Lectura Actual - Lectura Anterior).")
    created_at: datetime.datetime

    class Config:
        from_attributes = True