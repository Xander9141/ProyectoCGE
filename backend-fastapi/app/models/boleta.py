# app/models/boleta.py

from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Numeric, UniqueConstraint
from sqlalchemy.orm import relationship
from sqlalchemy.dialects.postgresql import UUID 
from sqlalchemy.sql import func
import uuid

from app.database import Base 

class Boleta(Base):
    # Nombre de la tabla
    __tablename__ = "boleta"

    # 4.4 Campos de la tabla 'boleta'
    id_boleta = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    
    # FK al cliente
    id_cliente = Column(UUID(as_uuid=True), ForeignKey("cliente.id_cliente"), nullable=False)
    
    anio = Column(Integer, nullable=False) 
    mes = Column(Integer, nullable=False)  

    # Campos monetarios (usamos Numeric para precisión decimal, tal como pide la pauta)
    kwh_total = Column(Numeric(10, 2), nullable=False)
    tarifa_base = Column(Numeric(10, 2), nullable=False)
    cargos = Column(Numeric(10, 2), nullable=False)
    iva = Column(Numeric(10, 2), nullable=False)
    total_pagar = Column(Numeric(10, 2), nullable=False)
    
    estado = Column(String, default="emitida") # 'emitida/enviada/pagada/anulada'
    created_at = Column(DateTime, server_default=func.now())

    # 💥 ÍNDICE ÚNICO (VALIDACIÓN CRÍTICA)
    # Evita que se duplique la boleta para un mismo cliente en el mismo mes/año.
    __table_args__ = (UniqueConstraint('id_cliente', 'anio', 'mes', name='_cliente_anio_mes_uc'),)

    # Relación inversa: Una boleta pertenece a UN cliente
    cliente = relationship("Cliente", back_populates="boletas")