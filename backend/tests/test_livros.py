"""
Testes de propriedade para o endpoint POST /livros e GET /livros.
Feature: biblioteca-web
"""

import sys
import os

# Garante que o diretório backend esteja no path para importar os módulos
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from hypothesis import given, settings, strategies as st, HealthCheck

from main import app
from database import Base, get_db
from models import Livro, Usuario

# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

@pytest.fixture()
def client():
    from sqlalchemy.pool import StaticPool

    engine = create_engine(
        "sqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    Base.metadata.create_all(bind=engine)

    def override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db

    with TestClient(app) as test_client:
        yield test_client, TestingSessionLocal

    app.dependency_overrides.pop(get_db, None)
    Base.metadata.drop_all(bind=engine)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _clear_db(SessionLocal):
    db = SessionLocal()
    try:
        db.query(Livro).delete()
        db.query(Usuario).delete()
        db.commit()
    finally:
        db.close()


def _get_token(test_client) -> str:
    """Cria um usuário e retorna o token JWT."""
    test_client.post(
        "/auth/register",
        json={"nome": "Teste", "usuario": "teste_livros", "senha": "senha123"},
    )
    response = test_client.post(
        "/auth/login",
        json={"usuario": "teste_livros", "senha": "senha123"},
    )
    return response.json()["access_token"]


# ---------------------------------------------------------------------------
# Property 7: Cadastro e listagem de livros são consistentes
# ---------------------------------------------------------------------------

# Feature: biblioteca-web, Property 7: Cadastro e listagem de livros são consistentes
@given(
    livros=st.lists(
        st.fixed_dictionaries({
            "titulo": st.text(min_size=1, max_size=50).filter(lambda s: s.strip() != ""),
            "autor": st.text(min_size=1, max_size=50).filter(lambda s: s.strip() != ""),
            "corredor": st.text(min_size=1, max_size=50).filter(lambda s: s.strip() != ""),
        }),
        min_size=1,
        max_size=5,
    )
)
@settings(max_examples=10, suppress_health_check=[HealthCheck.function_scoped_fixture])
def test_cadastro_e_listagem_de_livros_sao_consistentes(livros, client):
    """
    Validates: Requirements 3.2, 3.4

    Para qualquer conjunto de N livros com dados válidos cadastrados via POST /livros,
    a requisição GET /livros deve retornar uma lista contendo todos esses N livros
    com seus dados corretos (título, autor, corredor).
    """
    test_client, session_local = client
    _clear_db(session_local)

    token = _get_token(test_client)
    headers = {"Authorization": f"Bearer {token}"}

    # Cadastra todos os livros via POST /livros
    for livro in livros:
        response = test_client.post("/livros", json=livro, headers=headers)
        assert response.status_code == 201, (
            f"Falha ao cadastrar livro {livro}: {response.json()}"
        )

    # Busca a lista de livros via GET /livros
    response = test_client.get("/livros", headers=headers)
    assert response.status_code == 200

    lista = response.json()

    # Verifica que todos os N livros cadastrados aparecem na listagem
    for livro in livros:
        encontrado = any(
            item["titulo"] == livro["titulo"]
            and item["autor"] == livro["autor"]
            and item["corredor"] == livro["corredor"]
            for item in lista
        )
        assert encontrado, (
            f"Livro {livro} não encontrado na listagem. Lista retornada: {lista}"
        )
