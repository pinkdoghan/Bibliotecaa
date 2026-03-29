from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from auth_utils import get_current_user
from database import get_db
from models import Cliente, Livro, Reservado, Usuario
from schemas import ReservaCreate

router = APIRouter()


@router.get("")
def listar_reservas(
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_user),
):
    reservas = db.query(Reservado).all()
    return [
        {
            "id": r.id,
            "titulo_livro": r.livro.titulo,
            "nome_cliente": r.cliente.nome,
            "nome_usuario": r.usuario.nome,
            "data_reserva": r.data_reserva.isoformat(),
            "data_devolucao": r.data_devolucao.isoformat(),
        }
        for r in reservas
    ]


@router.post("", status_code=status.HTTP_201_CREATED)
def criar_reserva(
    reserva: ReservaCreate,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_user),
):
    livro = db.query(Livro).filter(Livro.id == reserva.livro_id).first()
    if not livro:
        raise HTTPException(status_code=404, detail="Livro não encontrado")

    cliente = db.query(Cliente).filter(Cliente.id == reserva.cliente_id).first()
    if not cliente:
        raise HTTPException(status_code=404, detail="Cliente não encontrado")

    if reserva.data_devolucao <= reserva.data_reserva:
        raise HTTPException(
            status_code=400,
            detail="Data de devolução deve ser posterior à data de reserva",
        )

    nova_reserva = Reservado(
        livro_id=reserva.livro_id,
        cliente_id=reserva.cliente_id,
        usuario_id=current_user.id,
        data_reserva=reserva.data_reserva,
        data_devolucao=reserva.data_devolucao,
    )
    db.add(nova_reserva)
    db.commit()
    db.refresh(nova_reserva)

    return {
        "id": nova_reserva.id,
        "livro_id": nova_reserva.livro_id,
        "cliente_id": nova_reserva.cliente_id,
        "usuario_id": nova_reserva.usuario_id,
        "data_reserva": nova_reserva.data_reserva,
        "data_devolucao": nova_reserva.data_devolucao,
    }
