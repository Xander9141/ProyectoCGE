# app/schemas/medidor.py

from pydantic import BaseModel, Field
from typing import Optional, List
import datetime
import uuid

# Importamos el esquema de lectura del cliente para anidar en MedidorRead
from app.schemas.cliente import ClienteRead 

# --- 1. Base Schema (Atributos compartidos) ---
class MedidorBase(BaseModel):
    # La clave foránea es obligatoria al crear un medidor
    id_cliente: uuid.UUID = Field(..., description="ID del cliente al que pertenece el medidor.")
    codigo_medidor: str = Field(..., max_length=50, description="Código único del medidor.")
    direccion_suministro: Optional[str] = Field(None, description="Dirección donde está instalado el medidor.")
    estado: Optional[bool] = Field(True, description="Estado operacional del medidor (Activo/Inactivo).")

# --- 2. Create Schema (POST) ---
class MedidorCreate(MedidorBase):
    # Hereda todos los campos de MedidorBase
    pass

# --- 3. Update Schema (PUT/PATCH) ---
class MedidorUpdate(BaseModel):
    # Todos los campos son Optional para permitir actualizaciones parciales
    id_cliente: Optional[uuid.UUID] = None
    codigo_medidor: Optional[str] = Field(None, max_length=50)
    direccion_suministro: Optional[str] = None
    estado: Optional[bool] = None

# --- 4. Read Schema (Response/GET) ---
class MedidorRead(MedidorBase):
    id_medidor: uuid.UUID
    created_at: datetime.datetime
    updated_at: datetime.datetime
    
    # Campo anidado para mostrar los datos completos del cliente al leer el medidor
    cliente: ClienteRead 

    class Config:
        from_attributes = True 

# -------------------------------------------------------------------------
# IMPORTANTE: Definir esquemas de Lectura aquí para evitar problemas de dependencia circular.
# Lo necesitaremos más adelante cuando hagamos el CRUD de Lecturas.
# -------------------------------------------------------------------------

class LecturaBase(BaseModel):
    valor_lectura: float = Field(..., gt=0, description="Valor numérico de la lectura del medidor.")
    fecha_lectura: datetime.datetime = Field(..., description="Fecha y hora exacta en que se tomó la lectura.")

class LecturaRead(LecturaBase):
    id_lectura: uuid.UUID
    id_medidor: uuid.UUID
    created_at: datetime.datetime
    
    class Config:
        from_attributes = True

# Actualizamos MedidorRead para incluir las lecturas (opcional)
class MedidorReadWithLecturas(MedidorRead):
    lecturas: List[LecturaRead] = []
    
    class Config:
        from_attributes = True