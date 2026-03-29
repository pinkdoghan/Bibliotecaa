"""
Testes de propriedade para o endpoint POST /auth/login.
Feature: biblioteca-web
"""

import sys
import os

# Garante que o diretório backend esteja no path para importar os módulos
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import time
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from jose import jwt

from hypothesis import given, settings, strategies as st, HealthCheck

from main import app
from database import Base, get_db
from models import Usuario

SECRET_KEY = "dev-secret-key-change-in-production"
ALGORITHM = "HS256"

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
        yield test_client, TestingSessionLocal

    app.dependency_overrides.pop(get_db, None)
    Base.metadata.drop_all(bind=engine)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _register(test_client, nome: str, usuario: str, senha: str):
    """Atalho para chamar POST /auth/register."""
    return test_client.post(
        "/auth/register",
        json={"nome": nome, "usuario": usuario, "senha": senha},
    )


def _login(test_client, usuario: str, senha: str):
    """Atalho para chamar POST /auth/login."""
    return test_client.post(
        "/auth/login",
        json={"usuario": usuario, "senha": senha},
    )


def _clear_db(SessionLocal):
    """Limpa todas as tabelas entre exemplos do hypothesis."""
    db = SessionLocal()
    try:
        db.query(Usuario).delete()
        db.commit()
    finally:
        db.close()


# ---------------------------------------------------------------------------
# Property 1: Login com credenciais válidas retorna JWT com expiração de 8 horas
# ---------------------------------------------------------------------------

# Feature: biblioteca-web, Property 1: Login com credenciais válidas retorna JWT com expiração de 8 horas
@given(
    nome=st.text(min_size=1, max_size=80).filter(lambda s: s.strip() != ""),
    usuario=st.text(
        min_size=1,
        max_size=40,
        alphabet=st.characters(whitelist_categories=("Lu", "Ll", "Nd"), whitelist_characters="_"),
    ).filter(lambda s: s.strip() != ""),
    senha=st.text(min_size=1, max_size=60, alphabet=st.characters(whitelist_categories=("Lu", "Ll", "Nd"), whitelist_characters="!@#$%_-")).filter(lambda s: s.strip() != ""),
)
@settings(max_examples=10, suppress_health_check=[HealthCheck.function_scoped_fixture])
def test_login_valido_jwt_expiracao_8_horas(nome, usuario, senha, client):
    """
    Validates: Requirements 1.2
    """
    test_client, session_local = client
    _clear_db(session_local)
    reg = _register(test_client, nome=nome, usuario=usuario, senha=senha)
    assert reg.status_code == 201

    before = int(time.time())
    response = _login(test_client, usuario=usuario, senha=senha)
    after = int(time.time())

    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data

    payload = jwt.decode(data["access_token"], SECRET_KEY, algorithms=[ALGORITHM])
    exp = payload["exp"]

    expected_exp_min = before + 8 * 3600 - 5
    expected_exp_max = after + 8 * 3600 + 5

    assert expected_exp_min <= exp <= expected_exp_max, (
        f"Expiração do JWT fora do intervalo esperado: exp={exp}, "
        f"esperado entre {expected_exp_min} e {expected_exp_max}"
    )


# ---------------------------------------------------------------------------
# Property 2: Credenciais inválidas retornam 401
# ---------------------------------------------------------------------------

# Feature: biblioteca-web, Property 2: Credenciais inválidas retornam 401
@given(
    usuario=st.text(min_size=1, max_size=40).filter(lambda s: s.strip() != ""),
    senha=st.text(min_size=1, max_size=40).filter(lambda s: s.strip() != ""),
)
@settings(max_examples=10, suppress_health_check=[HealthCheck.function_scoped_fixture])
def test_usuario_inexistente_retorna_401(usuario, senha, client):
    """
    Validates: Requirements 1.3
    """
    test_client, session_local = client
    _clear_db(session_local)
    response = _login(test_client, usuario=usuario, senha=senha)
    assert response.status_code == 401


# Feature: biblioteca-web, Property 2: Credenciais inválidas retornam 401
@given(
    nome=st.text(min_size=1, max_size=80).filter(lambda s: s.strip() != ""),
    usuario=st.text(
        min_size=1,
        max_size=40,
        alphabet=st.characters(whitelist_categories=("Lu", "Ll", "Nd"), whitelist_characters="_"),
    ).filter(lambda s: s.strip() != ""),
    senha_correta=st.text(min_size=1, max_size=60, alphabet=st.characters(whitelist_categories=("Lu", "Ll", "Nd"), whitelist_characters="!@#$%_-")).filter(lambda s: s.strip() != ""),
    senha_errada=st.text(min_size=1, max_size=60, alphabet=st.characters(whitelist_categories=("Lu", "Ll", "Nd"), whitelist_characters="!@#$%_-")).filter(lambda s: s.strip() != ""),
)
@settings(max_examples=10, suppress_health_check=[HealthCheck.function_scoped_fixture])
def test_senha_errada_retorna_401(nome, usuario, senha_correta, senha_errada, client):
    """
    Validates: Requirements 1.3
    """
    from hypothesis import assume
    assume(senha_errada != senha_correta)

    test_client, session_local = client
    _clear_db(session_local)
    reg = _register(test_client, nome=nome, usuario=usuario, senha=senha_correta)
    assert reg.status_code == 201

    response = _login(test_client, usuario=usuario, senha=senha_errada)
    assert response.status_code == 401
