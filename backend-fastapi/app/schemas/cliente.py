from pydantic import BaseModel, EmailStr, Field
from typing import Optional
import datetime
import uuid

# --- 1. Base Schema (Atributos compartidos) ---
class ClienteBase(BaseModel):
    # Field(...) asegura que el campo es obligatorio en el esquema base si no se usa Optional
    rut: str = Field(..., max_length=12, description="RUT o Razón Social del cliente, debe ser único.")
    nombre_razon: str
    email_contacto: Optional[EmailStr] = None
    telefono: Optional[str] = None
    direccion_facturacion: Optional[str] = None
    estado: Optional[bool] = True

# --- 2. Create Schema (POST) ---
class ClienteCreate(ClienteBase):
    # Hereda todos los campos de ClienteBase como obligatorios
    pass

# --- 3. Update Schema (PUT/PATCH) ---
# ESTA ES LA CLASE QUE DEBE ESTAR PRESENTE
class ClienteUpdate(BaseModel):
    # Todos los campos son Optional para permitir actualizaciones parciales (PUT/PATCH)
    rut: Optional[str] = Field(None, max_length=12, description="RUT o Razón Social del cliente, debe ser único.")
    nombre_razon: Optional[str] = None
    email_contacto: Optional[EmailStr] = None
    telefono: Optional[str] = None
    direccion_facturacion: Optional[str] = None
    estado: Optional[bool] = None

# --- 4. Read Schema (Response/GET) ---
class ClienteRead(ClienteBase):
    id_cliente: uuid.UUID
    created_at: datetime.datetime
    updated_at: datetime.datetime

    # Configuración requerida para que Pydantic lea desde el modelo ORM de SQLAlchemy
    class Config:
        from_attributes = True