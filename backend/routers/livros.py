from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from auth_utils import get_current_user
from database import get_db
from models import Livro, Usuario
from schemas import LivroCreate

router = APIRouter()


@router.get("")
def listar_livros(
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_user),
):
    livros = db.query(Livro).all()
    return [
        {"id": l.id, "titulo": l.titulo, "autor": l.autor, "corredor": l.corredor}
        for l in livros
    ]


@router.post("", status_code=status.HTTP_201_CREATED)
def cadastrar_livro(
    livro: LivroCreate,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_user),
):
    if not livro.titulo.strip():
        raise HTTPException(status_code=400, detail="titulo é obrigatório")
    if not livro.autor.strip():
        raise HTTPException(status_code=400, detail="autor é obrigatório")
    if not livro.corredor.strip():
        raise HTTPException(status_code=400, detail="corredor é obrigatório")

    novo_livro = Livro(titulo=livro.titulo, autor=livro.autor, corredor=livro.corredor)
    db.add(novo_livro)
    db.commit()
    db.refresh(novo_livro)

    return {
        "id": novo_livro.id,
        "titulo": novo_livro.titulo,
        "autor": novo_livro.autor,
        "corredor": novo_livro.corredor,
    }
