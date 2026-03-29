import re

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from auth_utils import get_current_user
from database import get_db
from models import Cliente, Usuario
from schemas import ClienteCreate

router = APIRouter()


@router.get("")
def listar_clientes(
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_user),
):
    clientes = db.query(Cliente).all()
    return [
        {"id": c.id, "nome": c.nome, "cpf": c.cpf, "telefone": c.telefone}
        for c in clientes
    ]


@router.post("", status_code=status.HTTP_201_CREATED)
def criar_cliente(
    cliente: ClienteCreate,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_user),
):
    # Validar campos obrigatórios não vazios
    if not cliente.nome or not cliente.nome.strip():
        raise HTTPException(status_code=400, detail="nome é obrigatório")
    if not cliente.cpf or not cliente.cpf.strip():
        raise HTTPException(status_code=400, detail="cpf é obrigatório")
    if not cliente.telefone or not cliente.telefone.strip():
        raise HTTPException(status_code=400, detail="telefone é obrigatório")

    # Validar formato do CPF: exatamente 11 dígitos numéricos
    if not re.fullmatch(r'\d{11}', cliente.cpf):
        raise HTTPException(
            status_code=400,
            detail="CPF deve conter exatamente 11 dígitos numéricos",
        )

    # Verificar unicidade do CPF
    existente = db.query(Cliente).filter(Cliente.cpf == cliente.cpf).first()
    if existente:
        raise HTTPException(
            status_code=409,
            detail="Cliente com este CPF já está cadastrado",
        )

    novo_cliente = Cliente(
        nome=cliente.nome.strip(),
        cpf=cliente.cpf,
        telefone=cliente.telefone.strip(),
    )
    db.add(novo_cliente)
    db.commit()
    db.refresh(novo_cliente)

    return {"id": novo_cliente.id, "nome": novo_cliente.nome, "cpf": novo_cliente.cpf, "telefone": novo_cliente.telefone}
