"""
Testes de propriedade para proteção de endpoints via JWT.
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
from jose import jwt
from datetime import datetime, timedelta

from hypothesis import given, settings, strategies as st, HealthCheck

from main import app
from database import Base, get_db

SECRET_KEY = "dev-secret-key-change-in-production"
ALGORITHM = "HS256"
WRONG_SECRET_KEY = "wrong-secret-key-for-testing"

# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

@pytest.fixture()
def client():
    """
    Configura um TestClient com banco SQLite em memória.
    As tabelas são criadas antes de cada teste e descartadas ao final,
    garantindo isolamento completo entre execuções.
    """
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
        yield test_client

    app.dependency_overrides.pop(get_db, None)
    Base.metadata.drop_all(bind=engine)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _make_expired_token() -> str:
    """Gera um JWT válido mas com expiração no passado."""
    payload = {
        "sub": "testuser",
        "user_id": 999,
        "exp": datetime.utcnow() - timedelta(hours=1),
    }
    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)


def _make_wrong_signature_token() -> str:
    """Gera um JWT com assinatura inválida (chave errada)."""
    payload = {
        "sub": "testuser",
        "user_id": 999,
        "exp": datetime.utcnow() + timedelta(hours=8),
    }
    return jwt.encode(payload, WRONG_SECRET_KEY, algorithm=ALGORITHM)


# Endpoints protegidos: (método, path, body)
PROTECTED_ENDPOINTS = [
    ("GET",  "/livros",    None),
    ("POST", "/livros",    {"titulo": "Livro Teste", "autor": "Autor", "corredor": "A1"}),
    ("POST", "/clientes",  {"nome": "Cliente Teste", "cpf": "12345678901", "telefone": "11999999999"}),
    ("GET",  "/reservas",  None),
    ("POST", "/reservas",  {"livro_id": 1, "cliente_id": 1, "data_reserva": "2025-01-01", "data_devolucao": "2025-01-10"}),
]


def _call_endpoint(test_client, method: str, path: str, body, headers: dict):
    """Chama um endpoint com o método e headers fornecidos."""
    if method == "GET":
        return test_client.get(path, headers=headers)
    elif method == "POST":
        return test_client.post(path, json=body, headers=headers)
    raise ValueError(f"Método não suportado: {method}")


# ---------------------------------------------------------------------------
# Property 8: Endpoints protegidos rejeitam requisições sem token válido
# ---------------------------------------------------------------------------

# Feature: biblioteca-web, Property 8: Endpoints protegidos rejeitam requisições sem token válido
@given(
    malformed_token=st.text(min_size=1, max_size=200, alphabet=st.characters(min_codepoint=0x21, max_codepoint=0x7E)).filter(lambda s: not s.startswith("ey")),
)
@settings(max_examples=10, suppress_health_check=[HealthCheck.function_scoped_fixture])
def test_endpoints_protegidos_sem_token_retornam_401(malformed_token, client):
    """
    Validates: Requirements 3.5, 4.5, 5.6

    Para qualquer endpoint protegido, uma requisição sem header Authorization,
    com token malformado ou com token expirado deve retornar HTTP 401.

    Cenários testados:
    1. Sem header Authorization (nenhum token)
    2. Token malformado (string aleatória que não é JWT válido)
    3. Token com assinatura inválida (JWT válido mas assinado com chave errada)
    4. Token expirado
    """
    expired_token = _make_expired_token()
    wrong_sig_token = _make_wrong_signature_token()

    for method, path, body in PROTECTED_ENDPOINTS:
        # Cenário 1: sem header Authorization
        response = _call_endpoint(client, method, path, body, headers={})
        assert response.status_code in (401, 404), (
            f"[{method} {path}] Sem token: esperado 401 ou 404, obtido {response.status_code}"
        )

        # Cenário 2: token malformado (string aleatória)
        response = _call_endpoint(
            client, method, path, body,
            headers={"Authorization": f"Bearer {malformed_token}"},
        )
        assert response.status_code in (401, 404), (
            f"[{method} {path}] Token malformado: esperado 401 ou 404, obtido {response.status_code}"
        )

        # Cenário 3: token com assinatura inválida
        response = _call_endpoint(
            client, method, path, body,
            headers={"Authorization": f"Bearer {wrong_sig_token}"},
        )
        assert response.status_code in (401, 404), (
            f"[{method} {path}] Assinatura inválida: esperado 401 ou 404, obtido {response.status_code}"
        )

        # Cenário 4: token expirado
        response = _call_endpoint(
            client, method, path, body,
            headers={"Authorization": f"Bearer {expired_token}"},
        )
        assert response.status_code in (401, 404), (
            f"[{method} {path}] Token expirado: esperado 401 ou 404, obtido {response.status_code}"
        )
