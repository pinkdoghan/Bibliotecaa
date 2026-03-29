"""
Testes de propriedade para o endpoint POST /clientes.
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
from sqlalchemy.pool import StaticPool

from hypothesis import given, settings, strategies as st, HealthCheck

from main import app
from database import Base, get_db
from models import Cliente, Usuario

# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

@pytest.fixture()
def client():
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

def _clear_db(session_local):
    db = session_local()
    try:
        db.query(Cliente).delete()
        db.query(Usuario).delete()
        db.commit()
    finally:
        db.close()


def _get_token(test_client) -> str:
    """Cria um usuário e retorna o token JWT."""
    test_client.post(
        "/auth/register",
        json={"nome": "Teste", "usuario": "teste_clientes", "senha": "senha123"},
    )
    response = test_client.post(
        "/auth/login",
        json={"usuario": "teste_clientes", "senha": "senha123"},
    )
    return response.json()["access_token"]


# ---------------------------------------------------------------------------
# Property 9: Cadastro de cliente com dados válidos cria registro persistido
# ---------------------------------------------------------------------------

# Feature: biblioteca-web, Property 9: Cadastro de cliente com dados válidos cria registro persistido
@given(
    nome=st.text(min_size=1, max_size=50).filter(lambda s: s.strip() != ""),
    cpf=st.from_regex(r'\d{11}', fullmatch=True),
    telefone=st.text(min_size=1, max_size=20).filter(lambda s: s.strip() != ""),
)
@settings(max_examples=10, suppress_health_check=[HealthCheck.function_scoped_fixture])
def test_cadastro_cliente_valido_cria_registro_persistido(nome, cpf, telefone, client):
    """
    Validates: Requirements 4.1

    Para qualquer conjunto de dados válidos (nome, CPF de 11 dígitos numéricos únicos,
    telefone não vazio), após cadastro bem-sucedido (201), o cliente deve existir no banco.
    """
    test_client, session_local = client
    _clear_db(session_local)

    token = _get_token(test_client)
    headers = {"Authorization": f"Bearer {token}"}

    response = test_client.post(
        "/clientes",
        json={"nome": nome, "cpf": cpf, "telefone": telefone},
        headers=headers,
    )
    assert response.status_code == 201, (
        f"Esperado 201, obtido {response.status_code}: {response.json()}"
    )

    # Verifica que o cliente foi persistido no banco
    db = session_local()
    try:
        cliente = db.query(Cliente).filter(Cliente.cpf == cpf).first()
        assert cliente is not None, f"Cliente com CPF {cpf} não encontrado no banco"
        assert cliente.nome == nome.strip()
        assert cliente.cpf == cpf
        assert cliente.telefone == telefone.strip()
    finally:
        db.close()


# ---------------------------------------------------------------------------
# Property 10: CPF duplicado retorna 409
# ---------------------------------------------------------------------------

# Feature: biblioteca-web, Property 10: CPF duplicado retorna 409
@given(
    cpf=st.from_regex(r'\d{11}', fullmatch=True),
)
@settings(max_examples=10, suppress_health_check=[HealthCheck.function_scoped_fixture])
def test_cpf_duplicado_retorna_409(cpf, client):
    """
    Validates: Requirements 4.2

    Para qualquer cliente já cadastrado, tentar cadastrar outro com o mesmo CPF
    deve retornar 409.
    """
    test_client, session_local = client
    _clear_db(session_local)

    token = _get_token(test_client)
    headers = {"Authorization": f"Bearer {token}"}

    payload = {"nome": "Cliente Original", "cpf": cpf, "telefone": "11999999999"}

    # Primeiro cadastro deve ser bem-sucedido
    response = test_client.post("/clientes", json=payload, headers=headers)
    assert response.status_code == 201, (
        f"Primeiro cadastro falhou com {response.status_code}: {response.json()}"
    )

    # Segundo cadastro com mesmo CPF deve retornar 409
    response = test_client.post(
        "/clientes",
        json={"nome": "Cliente Duplicado", "cpf": cpf, "telefone": "11888888888"},
        headers=headers,
    )
    assert response.status_code == 409, (
        f"Esperado 409 para CPF duplicado, obtido {response.status_code}: {response.json()}"
    )


# ---------------------------------------------------------------------------
# Property 11: CPF com formato inválido retorna 400
# ---------------------------------------------------------------------------

# Feature: biblioteca-web, Property 11: CPF com formato inválido retorna 400
@given(
    cpf=st.one_of(
        st.text(max_size=10),
        st.text(min_size=12),
        st.from_regex(r'[^\d]{1,11}'),
    ).filter(lambda s: not (len(s) == 11 and s.isdigit()))
)
@settings(max_examples=10, suppress_health_check=[HealthCheck.function_scoped_fixture])
def test_cpf_formato_invalido_retorna_400(cpf, client):
    """
    Validates: Requirements 4.3

    Para qualquer string que não seja exatamente 11 dígitos numéricos,
    a API deve retornar 400.
    """
    test_client, session_local = client
    _clear_db(session_local)

    token = _get_token(test_client)
    headers = {"Authorization": f"Bearer {token}"}

    response = test_client.post(
        "/clientes",
        json={"nome": "Cliente Teste", "cpf": cpf, "telefone": "11999999999"},
        headers=headers,
    )
    assert response.status_code == 400, (
        f"Esperado 400 para CPF inválido '{cpf}', obtido {response.status_code}: {response.json()}"
    )
