from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from typing import List
from sqlalchemy.orm import Session

import database
import models
import schemas

router = APIRouter()

models.Base.metadata.create_all(bind=database.engine)

# ---------------------------
# Seguridad con token simulado
# ---------------------------
security = HTTPBearer()

def verify_admin_token(credentials: HTTPAuthorizationCredentials = Depends(security)):
    if credentials.scheme != "Bearer" or credentials.credentials != "admin123":
        raise HTTPException(status_code=403, detail="Token inválido o no autorizado")
    return True

# ---------------------------
# Base de datos
# ---------------------------
def get_db():
    db = database.SessionLocal()
    try:
        yield db
    finally:
        db.close()

# ---------------------------
# Endpoints
# ---------------------------

# Bienvenida (sin protección)
@router.get("/")
def read_root():
    return "API de gestión de usuarios"

# Crear usuario (sin protección)
@router.post("/users", response_model=schemas.UserOut)
def create_user(user: schemas.UserCreate, db: Session = Depends(get_db)):
    db_user = models.User(
        name=user.name,
        email=user.email,
        password=user.password,
        role=user.role
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user

# Listar todos los usuarios (requiere admin)
@router.get("/users", response_model=List[schemas.UserOut])
def get_users(
    db: Session = Depends(get_db),
    is_admin: bool = Depends(verify_admin_token)
):
    users = db.query(models.User).all()
    return users

# Listar usuario específico (requiere admin)
@router.get("/users/{id}", response_model=schemas.UserOut)
def get_user(
    id: int,
    db: Session = Depends(get_db),
    is_admin: bool = Depends(verify_admin_token)
):
    user = db.query(models.User).filter(models.User.id == id).first()
    if not user:
        raise HTTPException(status_code=404, detail="Usuario no encontrado")
    return user

# Actualizar usuario (sin protección)
@router.put("/users/{id}", response_model=schemas.UserOut)
def update_user(user_id: int, user_update: schemas.UserCreate, db: Session = Depends(get_db)):
    db_user = db.query(models.User).filter(models.User.id == user_id).first()
    if not db_user:
        raise HTTPException(status_code=404, detail="Usuario no encontrado")

    db_user.name = user_update.name
    db_user.email = user_update.email
    db_user.role = user_update.role

    db.commit()
    db.refresh(db_user)
    return db_user

# Eliminar usuario (sin protección)
@router.delete("/users/{id}")
def delete_user(user_id: int, db: Session = Depends(get_db)):
    db_user = db.query(models.User).filter(models.User.id == user_id).first()
    if not db_user:
        raise HTTPException(status_code=404, detail="Usuario no encontrado")

    db.delete(db_user)
    db.commit()
    return {"message": "Usuario eliminado correctamente"}