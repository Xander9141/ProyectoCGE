from fastapi import APIRouter, Depends, HTTPException, status, Response
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from typing import List
import uuid
from datetime import date

from app.database import get_db
from app.models.lectura import LecturaConsumo
from app.models.medidor import Medidor 
from app.schemas.lectura import LecturaCreate, LecturaRead
from app.dependencies import get_current_operador 

router = APIRouter(
    tags=["Lecturas"],
)

# ----------------------------------------------------
# Lógica Auxiliar: Encontrar Lectura Anterior
# ----------------------------------------------------

def get_lectura_anterior(db: Session, id_medidor: uuid.UUID, anio: int, mes: int) -> LecturaConsumo | None:
    """
    Busca la lectura inmediatamente anterior a la fecha actual para el cálculo de consumo.
    Prioriza el mes anterior en el mismo año, o diciembre del año anterior.
    """
    
    # 1. Intentar buscar la lectura del mes/año anterior (La más probable)
    if mes == 1:
        mes_anterior = 12
        anio_anterior = anio - 1
    else:
        mes_anterior = mes - 1
        anio_anterior = anio

    lectura_anterior = db.query(LecturaConsumo).filter(
        LecturaConsumo.id_medidor == id_medidor,
        LecturaConsumo.anio == anio_anterior,
        LecturaConsumo.mes == mes_anterior
    ).first()

    if lectura_anterior:
        return lectura_anterior

    # 2. Si no se encuentra la lectura exacta del mes anterior, buscar la más reciente ANTERIOR
    lectura_anterior = db.query(LecturaConsumo).filter(
        LecturaConsumo.id_medidor == id_medidor,
        (LecturaConsumo.anio < anio) | 
        ((LecturaConsumo.anio == anio) & (LecturaConsumo.mes < mes))
    ).order_by(
        LecturaConsumo.anio.desc(), 
        LecturaConsumo.mes.desc()
    ).first()

    return lectura_anterior

# ----------------------------------------------------
# Lógica Auxiliar: Cálculo de Consumo (Reutilizable)
# ----------------------------------------------------

def calcular_kwh_consumidos(db_lectura_actual: LecturaConsumo, db: Session) -> int:
    """
    Calcula los kWh consumidos usando la lectura actual y la lectura anterior.
    """
    lectura_anterior_db = get_lectura_anterior(
        db, 
        db_lectura_actual.id_medidor, 
        db_lectura_actual.anio, 
        db_lectura_actual.mes
    )
    
    lectura_anterior_kwh = 0
    
    if lectura_anterior_db:
        lectura_anterior_kwh = lectura_anterior_db.lectura_kwh
    
    kwh_consumidos = db_lectura_actual.lectura_kwh - lectura_anterior_kwh
    
    # Asegurar que el consumo nunca sea negativo (ajuste de lógica de negocio)
    if kwh_consumidos < 0:
        kwh_consumidos = 0
        
    return kwh_consumidos


# ----------------------------------------------------
# 1. CREATE (Registrar una nueva lectura con cálculo y Auditoría)
# ----------------------------------------------------
@router.post("/", response_model=LecturaRead, status_code=status.HTTP_201_CREATED)
def create_lectura(
    lectura_data: LecturaCreate, 
    db: Session = Depends(get_db), 
):
    # 1. Validar que el medidor exista
    medidor_exists = db.query(Medidor).filter(Medidor.id_medidor == lectura_data.id_medidor).first()
    if not medidor_exists:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="El medidor especificado no existe.")

    # 2. Crear el objeto ORM con los datos de entrada
    db_lectura = LecturaConsumo(**lectura_data.model_dump())
    
    db_lectura.operador_id = "TEST-SIN-AUTH-OPERADOR-01" 

    # 3. Guardar la lectura en la DB
    try:
        db.add(db_lectura)
        db.commit()
        db.refresh(db_lectura)
        
        # 4. Calcular kWh consumidos usando la función refactorizada
        kwh_consumidos = calcular_kwh_consumidos(db_lectura, db)
        
        # 5. Retornar el esquema de lectura completo, incluyendo el cálculo
        lectura_dict = db_lectura.__dict__
        lectura_dict["kwh_consumidos"] = kwh_consumidos 
        
        return LecturaRead(**lectura_dict)
        
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, 
            detail=f"Ya existe una lectura registrada para el medidor {lectura_data.id_medidor} en el mes {lectura_data.mes}/{lectura_data.anio}. (Validación de no duplicar mes/año)."
        )

# ----------------------------------------------------
# 2. READ ALL by Medidor (Listar lecturas de un medidor)
# ----------------------------------------------------
@router.get("/medidor/{id_medidor}", response_model=List[LecturaRead])
def read_lecturas_by_medidor(id_medidor: uuid.UUID, db: Session = Depends(get_db)):
    
    lecturas_db = db.query(LecturaConsumo).filter(LecturaConsumo.id_medidor == id_medidor).order_by(LecturaConsumo.anio.asc(), LecturaConsumo.mes.asc()).all()

    if not lecturas_db:
        return []

    lecturas_read = []
    
    lecturas_ordenadas = sorted(lecturas_db, key=lambda x: (x.anio, x.mes))
    lectura_anterior_kwh = 0

    # Procesar y calcular kwh_consumidos para cada lectura
    for db_lectura in lecturas_ordenadas:
        kwh_actual = db_lectura.lectura_kwh
        kwh_consumidos = kwh_actual - lectura_anterior_kwh
        
        if kwh_consumidos < 0:
            kwh_consumidos = 0 

        lectura_dict = db_lectura.__dict__.copy()
        lectura_dict["kwh_consumidos"] = kwh_consumidos
        lecturas_read.append(LecturaRead(**lectura_dict))
        
        lectura_anterior_kwh = kwh_actual

    return lecturas_read

# ----------------------------------------------------
# 3. READ ONE (Obtener una lectura por ID)
# ----------------------------------------------------
@router.get("/{lectura_id}", response_model=LecturaRead)
def read_lectura(lectura_id: uuid.UUID, db: Session = Depends(get_db)):
    db_lectura = db.query(LecturaConsumo).filter(LecturaConsumo.id_lectura == lectura_id).first()
    
    if db_lectura is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Lectura no encontrada")

    # Recalcular el consumo usando la función refactorizada
    kwh_consumidos = calcular_kwh_consumidos(db_lectura, db)

    lectura_dict = db_lectura.__dict__
    lectura_dict["kwh_consumidos"] = kwh_consumidos
    
    return LecturaRead(**lectura_dict)