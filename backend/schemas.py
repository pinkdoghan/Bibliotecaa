from datetime import date
from pydantic import BaseModel


class UsuarioCreate(BaseModel):
    nome: str
    usuario: str
    senha: str


class LoginRequest(BaseModel):
    usuario: str
    senha: str


class LivroCreate(BaseModel):
    titulo: str
    autor: str
    corredor: str


class ClienteCreate(BaseModel):
    nome: str
    cpf: str
    telefone: str


class ReservaCreate(BaseModel):
    livro_id: int
    cliente_id: int
    data_reserva: date
    data_devolucao: date
