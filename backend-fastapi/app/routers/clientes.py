# app/routers/clientes.py

from fastapi import APIRouter, Depends, HTTPException, status, Response
from sqlalchemy.orm import Session
from typing import List
import uuid

from app.database import get_db
from app.models.cliente import Cliente
from app.schemas.cliente import ClienteCreate, ClienteUpdate, ClienteRead

# El router ya no tiene prefix="/api/clientes", porque ese prefix se agrega en app/main.py
# Esto soluciona la duplicación de rutas.
router = APIRouter(
    tags=["Clientes"]      
)

# ----------------------------------------------------
# 1. CREATE (Crear un nuevo cliente)
# ----------------------------------------------------
@router.post("/", response_model=ClienteRead, status_code=status.HTTP_201_CREATED)
def create_cliente(cliente_data: ClienteCreate, db: Session = Depends(get_db)):
    # 1. Verificar si el RUT ya existe
    db_cliente = db.query(Cliente).filter(Cliente.rut == cliente_data.rut).first()
    if db_cliente:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="El RUT ya se encuentra registrado.")

    # 2. Crear el objeto ORM 
    db_cliente = Cliente(**cliente_data.model_dump())
    
    # 3. Guardar en la Base de Datos
    db.add(db_cliente)
    db.commit()
    db.refresh(db_cliente)
    
    return db_cliente

# ----------------------------------------------------
# 2. READ ALL (Listar todos los clientes)
# ----------------------------------------------------
@router.get("/", response_model=List[ClienteRead])
def read_clientes(db: Session = Depends(get_db)):
    clientes = db.query(Cliente).all()
    return clientes

# ----------------------------------------------------
# 3. READ ONE (Obtener un cliente por ID)
# ----------------------------------------------------
@router.get("/{cliente_id}", response_model=ClienteRead)
def read_cliente(cliente_id: uuid.UUID, db: Session = Depends(get_db)):
    db_cliente = db.query(Cliente).filter(Cliente.id_cliente == cliente_id).first()
    if db_cliente is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Cliente no encontrado")
    return db_cliente

# ----------------------------------------------------
# 4. UPDATE (Actualizar un cliente por ID)
# ----------------------------------------------------
@router.put("/{cliente_id}", response_model=ClienteRead)
def update_cliente(cliente_id: uuid.UUID, cliente_data: ClienteUpdate, db: Session = Depends(get_db)):
    db_cliente = db.query(Cliente).filter(Cliente.id_cliente == cliente_id).first()
    
    if db_cliente is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Cliente no encontrado")

    # 1. Manejar la verificación de RUT si se intenta cambiar
    if cliente_data.rut is not None and cliente_data.rut != db_cliente.rut:
        # Busca si el nuevo RUT ya existe en otro cliente
        rut_exists = db.query(Cliente).filter(Cliente.rut == cliente_data.rut).filter(Cliente.id_cliente != cliente_id).first()
        if rut_exists:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="El nuevo RUT ya se encuentra registrado en otro cliente.")

    # 2. Actualizar solo los campos que no son None (actualización parcial)
    update_data = cliente_data.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_cliente, key, value)

    # 3. Guardar cambios
    db.add(db_cliente)
    db.commit()
    db.refresh(db_cliente)
    
    return db_cliente

# ----------------------------------------------------
# 5. DELETE (Eliminar un cliente por ID)
# ----------------------------------------------------
@router.delete("/{cliente_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_cliente(cliente_id: uuid.UUID, db: Session = Depends(get_db)):
    db_cliente = db.query(Cliente).filter(Cliente.id_cliente == cliente_id)
    
    if db_cliente.first() is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Cliente no encontrado")

    db_cliente.delete(synchronize_session=False)
    db.commit()
    
    # Devuelve una respuesta vacía 204
    return Response(status_code=status.HTTP_204_NO_CONTENT)