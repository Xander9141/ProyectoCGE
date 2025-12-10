# app/models/cliente.py

from sqlalchemy import Column, String, Boolean, DateTime
from sqlalchemy.dialects.postgresql import UUID 
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship 
import uuid

# Importamos la Base de nuestro archivo database.py
from app.database import Base 

class Cliente(Base):
    # Mapeo a la tabla en la BD
    __tablename__ = "cliente"

    # Clave primaria (PK, UUID/serial)
    id_cliente = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    
    # Campos de la tabla 'cliente' (Requerimiento 4.1)
    rut = Column(String(12), unique=True, index=True, nullable=False) 
    nombre_razon = Column(String, nullable=False)
    email_contacto = Column(String)
    telefono = Column(String)
    direccion_facturacion = Column(String)
    estado = Column(Boolean, default=True) 

    # Campos de Auditoría (Requerimiento 5)
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())

    # Relaciones One-to-Many: Un cliente tiene múltiples...
    # 1. Medidores (back_populates="cliente" definido en medidor.py)
    medidores = relationship("Medidor", back_populates="cliente")

    # 2. Boletas (back_populates="cliente" definido en boleta.py)
    # 💥 ESTA RELACIÓN FALTABA Y CAUSABA EL KeyError: 'boletas'
    boletas = relationship("Boleta", back_populates="cliente")