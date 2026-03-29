from sqlalchemy import Column, Integer, String, Date, ForeignKey
from sqlalchemy.orm import relationship
from database import Base


class Usuario(Base):
    __tablename__ = "usuario"

    id = Column(Integer, primary_key=True, autoincrement=True)
    nome = Column(String(100), nullable=False)
    usuario = Column(String(50), nullable=False, unique=True)
    senha = Column(String(255), nullable=False)

    reservas = relationship("Reservado", back_populates="usuario")


class Livro(Base):
    __tablename__ = "livros"

    id = Column(Integer, primary_key=True, autoincrement=True)
    titulo = Column(String(200), nullable=False)
    autor = Column(String(100), nullable=False)
    corredor = Column(String(50), nullable=False)

    reservas = relationship("Reservado", back_populates="livro")


class Cliente(Base):
    __tablename__ = "clientes"

    id = Column(Integer, primary_key=True, autoincrement=True)
    nome = Column(String(100), nullable=False)
    cpf = Column(String(11), nullable=False, unique=True)
    telefone = Column(String(20), nullable=False)

    reservas = relationship("Reservado", back_populates="cliente")


class Reservado(Base):
    __tablename__ = "reservado"

    id = Column(Integer, primary_key=True, autoincrement=True)
    livro_id = Column(Integer, ForeignKey("livros.id"), nullable=False)
    cliente_id = Column(Integer, ForeignKey("clientes.id"), nullable=False)
    usuario_id = Column(Integer, ForeignKey("usuario.id"), nullable=False)
    data_reserva = Column(Date, nullable=False)
    data_devolucao = Column(Date, nullable=False)

    livro = relationship("Livro", back_populates="reservas")
    cliente = relationship("Cliente", back_populates="reservas")
    usuario = relationship("Usuario", back_populates="reservas")
