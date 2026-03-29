"""
Testes de propriedade para o endpoint POST /reservas.
Feature: biblioteca-web
"""

import sys
import os

# Garante que o diretório backend esteja no path para importar os módulos
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import pytest
from datetime import date, timedelta
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from hypothesis import given, settings, strategies as st, HealthCheck

from main import app
from database import Base, get_db
from models import Reservado, Livro, Cliente, Usuario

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
        db.query(Reservado).delete()
        db.query(Livro).delete()
        db.query(Cliente).delete()
        db.query(Usuario).delete()
        db.commit()
    finally:
        db.close()


def _setup_dados(test_client):
    """Cria um usuário, um livro e um cliente. Retorna (token, livro_id, cliente_id, usuario_id)."""
    # Registra e autentica o usuário
    test_client.post(
        "/auth/register",
        json={"nome": "Funcionario Teste", "usuario": "func_reservas", "senha": "senha123"},
    )
    login_resp = test_client.post(
        "/auth/login",
        json={"usuario": "func_reservas", "senha": "senha123"},
    )
    token = login_resp.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # Obtém o usuario_id via listagem ou pelo próprio token — criamos um livro para descobrir
    # Cadastra livro
    livro_resp = test_client.post(
        "/livros",
        json={"titulo": "Livro Teste", "autor": "Autor Teste", "corredor": "A1"},
        headers=headers,
    )
    livro_id = livro_resp.json()["id"]

    # Cadastra cliente
    cliente_resp = test_client.post(
        "/clientes",
        json={"nome": "Cliente Teste", "cpf": "12345678901", "telefone": "11999999999"},
        headers=headers,
    )
    cliente_id = cliente_resp.json()["id"]

    # Descobre o usuario_id criando uma reserva válida e lendo o campo usuario_id
    reserva_resp = test_client.post(
        "/reservas",
        json={
            "livro_id": livro_id,
            "cliente_id": cliente_id,
            "data_reserva": "2030-01-01",
            "data_devolucao": "2030-01-02",
        },
        headers=headers,
    )
    usuario_id = reserva_resp.json()["usuario_id"]

    return token, livro_id, cliente_id, usuario_id


# ---------------------------------------------------------------------------
# Property 12: Criação de reserva associa o usuário autenticado como responsável
# ---------------------------------------------------------------------------

# Feature: biblioteca-web, Property 12: Criação de reserva associa o usuário autenticado como responsável
@given(
    offset_dias=st.integers(min_value=1, max_value=365),
)
@settings(max_examples=10, suppress_health_check=[HealthCheck.function_scoped_fixture])
def test_reserva_associa_usuario_autenticado(offset_dias, client):
    """
    Validates: Requirements 5.1, 5.2

    Para qualquer reserva criada com dados válidos por um usuário autenticado,
    o campo usuario_id da reserva persistida deve corresponder ao ID do usuário
    cujo token JWT foi utilizado.
    """
    test_client, session_local = client
    _clear_db(session_local)

    token, livro_id, cliente_id, usuario_id = _setup_dados(test_client)
    headers = {"Authorization": f"Bearer {token}"}

    data_reserva = date(2030, 6, 1)
    data_devolucao = data_reserva + timedelta(days=offset_dias)

    response = test_client.post(
        "/reservas",
        json={
            "livro_id": livro_id,
            "cliente_id": cliente_id,
            "data_reserva": data_reserva.strftime("%Y-%m-%d"),
            "data_devolucao": data_devolucao.strftime("%Y-%m-%d"),
        },
        headers=headers,
    )
    assert response.status_code == 201, (
        f"Esperado 201, obtido {response.status_code}: {response.json()}"
    )

    reserva_id = response.json()["id"]

    # Verifica no banco que usuario_id corresponde ao usuário autenticado
    db = session_local()
    try:
        reserva = db.query(Reservado).filter(Reservado.id == reserva_id).first()
        assert reserva is not None, "Reserva não encontrada no banco"
        assert reserva.usuario_id == usuario_id, (
            f"usuario_id esperado {usuario_id}, obtido {reserva.usuario_id}"
        )
    finally:
        db.close()


# ---------------------------------------------------------------------------
# Property 13: Data de devolução inválida retorna 400
# ---------------------------------------------------------------------------

# Feature: biblioteca-web, Property 13: Data de devolução inválida retorna 400
@given(
    data_reserva=st.dates(
        min_value=date(2020, 1, 1),
        max_value=date(2040, 12, 31),
    ),
    offset=st.integers(min_value=0, max_value=365),
)
@settings(max_examples=10, suppress_health_check=[HealthCheck.function_scoped_fixture])
def test_data_devolucao_invalida_retorna_400(data_reserva, offset, client):
    """
    Validates: Requirements 5.3

    Para qualquer par de datas onde data_devolucao <= data_reserva,
    a API deve retornar 400.
    """
    test_client, session_local = client
    _clear_db(session_local)

    token, livro_id, cliente_id, _ = _setup_dados(test_client)
    headers = {"Authorization": f"Bearer {token}"}

    # data_devolucao <= data_reserva (subtrai offset dias ou igual)
    data_devolucao = data_reserva - timedelta(days=offset)

    response = test_client.post(
        "/reservas",
        json={
            "livro_id": livro_id,
            "cliente_id": cliente_id,
            "data_reserva": data_reserva.strftime("%Y-%m-%d"),
            "data_devolucao": data_devolucao.strftime("%Y-%m-%d"),
        },
        headers=headers,
    )
    assert response.status_code == 400, (
        f"Esperado 400 para data_devolucao={data_devolucao} <= data_reserva={data_reserva}, "
        f"obtido {response.status_code}: {response.json()}"
    )


# ---------------------------------------------------------------------------
# Property 15: Reserva com referências inexistentes retorna 404
# ---------------------------------------------------------------------------

# Feature: biblioteca-web, Property 15: Reserva com referências inexistentes retorna 404
@given(
    usar_livro_invalido=st.booleans(),
)
@settings(max_examples=10, suppress_health_check=[HealthCheck.function_scoped_fixture])
def test_reserva_referencias_inexistentes_retorna_404(usar_livro_invalido, client):
    """
    Validates: Requirements 5.7

    Para qualquer livro_id ou cliente_id que não exista no banco,
    a API deve retornar 404.
    """
    test_client, session_local = client
    _clear_db(session_local)

    token, livro_id, cliente_id, _ = _setup_dados(test_client)
    headers = {"Authorization": f"Bearer {token}"}

    ID_INEXISTENTE = 99999

    if usar_livro_invalido:
        payload_livro_id = ID_INEXISTENTE
        payload_cliente_id = cliente_id
    else:
        payload_livro_id = livro_id
        payload_cliente_id = ID_INEXISTENTE

    response = test_client.post(
        "/reservas",
        json={
            "livro_id": payload_livro_id,
            "cliente_id": payload_cliente_id,
            "data_reserva": "2030-01-01",
            "data_devolucao": "2030-01-02",
        },
        headers=headers,
    )
    assert response.status_code == 404, (
        f"Esperado 404 para referência inexistente, obtido {response.status_code}: {response.json()}"
    )


# ---------------------------------------------------------------------------
# Property 14: Listagem de reservas retorna dados relacionados completos
# ---------------------------------------------------------------------------

# Feature: biblioteca-web, Property 14: Listagem de reservas retorna dados relacionados completos
@given(
    n=st.integers(min_value=1, max_value=3),
)
@settings(max_examples=10, suppress_health_check=[HealthCheck.function_scoped_fixture])
def test_listagem_reservas_retorna_dados_relacionados_completos(n, client):
    """
    Validates: Requirements 5.5

    Para qualquer conjunto de N reservas cadastradas, a requisição GET /reservas
    deve retornar todas as N reservas, cada uma contendo os dados do livro
    (titulo_livro), do cliente (nome_cliente) e do usuário responsável
    (nome_usuario), além das datas.
    """
    test_client, session_local = client
    _clear_db(session_local)

    # Registra e autentica o usuário
    test_client.post(
        "/auth/register",
        json={"nome": "Funcionario Lista", "usuario": "func_lista", "senha": "senha123"},
    )
    login_resp = test_client.post(
        "/auth/login",
        json={"usuario": "func_lista", "senha": "senha123"},
    )
    token = login_resp.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # Cria N reservas, cada uma com livro e cliente únicos (para evitar conflito de CPF)
    for i in range(n):
        livro_resp = test_client.post(
            "/livros",
            json={"titulo": f"Livro {i}", "autor": f"Autor {i}", "corredor": f"A{i}"},
            headers=headers,
        )
        livro_id = livro_resp.json()["id"]

        cpf = str(10000000000 + i).zfill(11)
        cliente_resp = test_client.post(
            "/clientes",
            json={"nome": f"Cliente {i}", "cpf": cpf, "telefone": f"1199999{i:04d}"},
            headers=headers,
        )
        cliente_id = cliente_resp.json()["id"]

        test_client.post(
            "/reservas",
            json={
                "livro_id": livro_id,
                "cliente_id": cliente_id,
                "data_reserva": "2030-01-01",
                "data_devolucao": "2030-01-02",
            },
            headers=headers,
        )

    # Verifica GET /reservas
    response = test_client.get("/reservas", headers=headers)
    assert response.status_code == 200, (
        f"Esperado 200, obtido {response.status_code}: {response.json()}"
    )

    reservas = response.json()
    assert len(reservas) >= n, (
        f"Esperado ao menos {n} reservas, obtido {len(reservas)}"
    )

    campos_obrigatorios = {"id", "titulo_livro", "nome_cliente", "nome_usuario", "data_reserva", "data_devolucao"}
    for reserva in reservas:
        assert campos_obrigatorios.issubset(reserva.keys()), (
            f"Campos ausentes na reserva: {campos_obrigatorios - reserva.keys()}"
        )
        assert reserva["titulo_livro"], "titulo_livro não pode ser vazio"
        assert reserva["nome_cliente"], "nome_cliente não pode ser vazio"
        assert reserva["nome_usuario"], "nome_usuario não pode ser vazio"
        assert reserva["data_reserva"], "data_reserva não pode ser vazio"
        assert reserva["data_devolucao"], "data_devolucao não pode ser vazio"
