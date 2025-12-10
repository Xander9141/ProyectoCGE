# app/models/lectura.py

from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, UniqueConstraint
from sqlalchemy.orm import relationship
from sqlalchemy.dialects.postgresql import UUID 
from sqlalchemy.sql import func
import uuid

from app.database import Base 

class LecturaConsumo(Base):
    # Nombre de la tabla
    __tablename__ = "lectura_consumo"

    # 4.3 Campos de la tabla 'lectura_consumo'
    id_lectura = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    
    # FK al medidor
    id_medidor = Column(UUID(as_uuid=True), ForeignKey("medidor.id_medidor"), nullable=False)
    
    anio = Column(Integer, nullable=False) # YYYY
    mes = Column(Integer, nullable=False)  # 1-12
    lectura_kwh = Column(Integer, nullable=False) # entero >= 0
    observacion = Column(String, nullable=True)
    created_at = Column(DateTime, server_default=func.now())

    # 💥 ÍNDICE ÚNICO (VALIDACIÓN CRÍTICA)
    # Evita que se duplique el registro de lectura para un mismo medidor en el mismo mes/año.
    __table_args__ = (UniqueConstraint('id_medidor', 'anio', 'mes', name='_medidor_anio_mes_uc'),)

    # Relación inversa: Una lectura pertenece a UN medidor
    medidor = relationship("Medidor", back_populates="lecturas")