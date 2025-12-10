# app/routers/medidores.py

from fastapi import APIRouter, Depends, HTTPException, status, Response
from sqlalchemy.orm import Session, joinedload
from sqlalchemy.exc import IntegrityError
from typing import List
import uuid

from app.database import get_db
from app.models.medidor import Medidor
from app.models.cliente import Cliente
from app.schemas.medidor import MedidorCreate, MedidorUpdate, MedidorRead 

router = APIRouter(
    tags=["Medidores"],
)

# ----------------------------------------------------
# 1. CREATE (Crear un nuevo medidor)
# ----------------------------------------------------
@router.post("/", response_model=MedidorRead, status_code=status.HTTP_201_CREATED)
def create_medidor(medidor_data: MedidorCreate, db: Session = Depends(get_db)):
    # 1. Verificar si el cliente existe (Validación FK)
    cliente_exists = db.query(Cliente).filter(Cliente.id_cliente == medidor_data.id_cliente).first()
    if not cliente_exists:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="El cliente especificado no existe.")

    # 2. Verificar si el codigo_medidor ya existe (✅ CORREGIDO)
    db_medidor = db.query(Medidor).filter(Medidor.codigo_medidor == medidor_data.codigo_medidor).first()
    if db_medidor:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="El código del medidor ya se encuentra registrado.")

    # 3. Crear el objeto ORM y guardar
    try:
        db_medidor = Medidor(**medidor_data.model_dump()) 
        
        db.add(db_medidor)
        db.commit()
        db.refresh(db_medidor)
        
        return db_medidor
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Error de integridad de datos.")


# ----------------------------------------------------
# 2. READ ALL (Listar todos los medidores)
# ----------------------------------------------------
@router.get("/", response_model=List[MedidorRead])
def read_medidores(db: Session = Depends(get_db)):
    medidores = db.query(Medidor).options(joinedload(Medidor.cliente)).all()
    return medidores

# ----------------------------------------------------
# 3. READ ONE (Obtener un medidor por ID)
# ----------------------------------------------------
@router.get("/{medidor_id}", response_model=MedidorRead)
def read_medidor(medidor_id: uuid.UUID, db: Session = Depends(get_db)):
    db_medidor = db.query(Medidor).options(joinedload(Medidor.cliente)).filter(Medidor.id_medidor == medidor_id).first()
    
    if db_medidor is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Medidor no encontrado")
        
    return db_medidor

# ----------------------------------------------------
# 4. UPDATE (Actualizar un medidor por ID)
# ----------------------------------------------------
@router.put("/{medidor_id}", response_model=MedidorRead)
def update_medidor(medidor_id: uuid.UUID, medidor_data: MedidorUpdate, db: Session = Depends(get_db)):
    db_medidor = db.query(Medidor).filter(Medidor.id_medidor == medidor_id).first()
    
    if db_medidor is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Medidor no encontrado")

    # 1. Manejar la verificación de codigo_medidor si se intenta cambiar (✅ CORREGIDO)
    if medidor_data.codigo_medidor is not None and medidor_data.codigo_medidor != db_medidor.codigo_medidor:
        # Busca si el nuevo código ya existe en otro medidor
        codigo_exists = db.query(Medidor).filter(
            Medidor.codigo_medidor == medidor_data.codigo_medidor
        ).filter(
            Medidor.id_medidor != medidor_id
        ).first()
        if codigo_exists:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="El nuevo código del medidor ya se encuentra registrado.")
    
    # 2. Manejar la verificación de id_cliente si se intenta cambiar
    if medidor_data.id_cliente is not None and medidor_data.id_cliente != db_medidor.id_cliente:
          cliente_exists = db.query(Cliente).filter(Cliente.id_cliente == medidor_data.id_cliente).first()
          if not cliente_exists:
              raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="El nuevo cliente especificado para el medidor no existe.")

    # 3. Actualizar solo los campos que no son None (actualización parcial)
    update_data = medidor_data.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_medidor, key, value)

    # 4. Guardar cambios
    db.add(db_medidor)
    db.commit()
    db.refresh(db_medidor)
    
    return db_medidor

# ----------------------------------------------------
# 5. DELETE (Eliminar un medidor por ID)
# ----------------------------------------------------
@router.delete("/{medidor_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_medidor(medidor_id: uuid.UUID, db: Session = Depends(get_db)):
    db_medidor = db.query(Medidor).filter(Medidor.id_medidor == medidor_id)
    
    if db_medidor.first() is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Medidor no encontrado")

    db_medidor.delete(synchronize_session=False)
    db.commit()
    
    return Response(status_code=status.HTTP_204_NO_CONTENT)