# app/models/medidor.py

from sqlalchemy import Column, String, Boolean, DateTime, ForeignKey, Integer, Sequence # <-- Importados Integer y Sequence
from sqlalchemy.orm import relationship
from sqlalchemy.dialects.postgresql import UUID 
from sqlalchemy.sql import func
import uuid

from app.database import Base # Importamos la Base

# 1. Definimos la secuencia (empezará en 1000)
medidor_codigo_seq = Sequence('medidor_codigo_seq', start=1000, increment=1) 

class Medidor(Base):
    # Nombre de la tabla en la BD
    __tablename__ = "medidor"

    # 4.2 Campos de la tabla 'medidor'
    id_medidor = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    
    # 💥 MODIFICACIÓN CLAVE: Código Autogenerado (Integer Secuencial)
    codigo_medidor = Column(Integer, 
                            medidor_codigo_seq, # Asocia la secuencia
                            server_default=medidor_codigo_seq.next_value(), # Asegura que la BD genere el valor
                            unique=True, 
                            nullable=False) # Ahora es un número entero
    
    # 💥 CLAVE FORÁNEA (FK) al cliente
    id_cliente = Column(UUID(as_uuid=True), ForeignKey("cliente.id_cliente"), nullable=False) 
    
    direccion_suministro = Column(String)
    estado = Column(Boolean, default=True) # activo/inactivo

    # Campos de Auditoría
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())

    # Relación inversa: Un medidor pertenece a UN cliente.
    cliente = relationship("Cliente", back_populates="medidores")

    # Relación: Un medidor tiene múltiples lecturas (1..N)
    lecturas = relationship("LecturaConsumo", back_populates="medidor")