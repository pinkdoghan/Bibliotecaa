import os
from datetime import datetime, timedelta

from fastapi import APIRouter, Depends, HTTPException, status
from jose import jwt
from passlib.context import CryptContext
from sqlalchemy.orm import Session

from database import get_db
from models import Usuario
from schemas import LoginRequest, UsuarioCreate

router = APIRouter()

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret-key-change-in-production")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_HOURS = 8


@router.post("/register", status_code=status.HTTP_201_CREATED)
def register(usuario_data: UsuarioCreate, db: Session = Depends(get_db)):
    # Validar campos obrigatórios não vazios
    if not usuario_data.nome.strip():
        raise HTTPException(status_code=400, detail="nome é obrigatório")
    if not usuario_data.usuario.strip():
        raise HTTPException(status_code=400, detail="usuario é obrigatório")
    if not usuario_data.senha.strip():
        raise HTTPException(status_code=400, detail="senha é obrigatória")

    # Verificar unicidade do campo usuario
    existente = db.query(Usuario).filter(Usuario.usuario == usuario_data.usuario).first()
    if existente:
        raise HTTPException(status_code=409, detail="Nome de usuário já está em uso")

    # Hash da senha com bcrypt
    senha_hash = pwd_context.hash(usuario_data.senha)

    novo_usuario = Usuario(
        nome=usuario_data.nome,
        usuario=usuario_data.usuario,
        senha=senha_hash,
    )
    db.add(novo_usuario)
    db.commit()
    db.refresh(novo_usuario)

    return {"id": novo_usuario.id, "nome": novo_usuario.nome, "usuario": novo_usuario.usuario}


@router.post("/login")
def login(login_data: LoginRequest, db: Session = Depends(get_db)):
    # Validar campos obrigatórios não vazios
    if not login_data.usuario.strip():
        raise HTTPException(status_code=400, detail="usuario é obrigatório")
    if not login_data.senha.strip():
        raise HTTPException(status_code=400, detail="senha é obrigatória")

    # Buscar usuário no banco
    usuario = db.query(Usuario).filter(Usuario.usuario == login_data.usuario).first()

    # Verificar credenciais
    if not usuario or not pwd_context.verify(login_data.senha, usuario.senha):
        raise HTTPException(status_code=401, detail="Usuário ou senha inválidos")

    # Gerar JWT com expiração de 8 horas
    expire = datetime.utcnow() + timedelta(hours=ACCESS_TOKEN_EXPIRE_HOURS)
    payload = {
        "sub": usuario.usuario,
        "user_id": usuario.id,
        "exp": expire,
    }
    access_token = jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)

    return {"access_token": access_token, "token_type": "bearer"}
