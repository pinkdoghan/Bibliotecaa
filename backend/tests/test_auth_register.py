"""
Testes de propriedade para o endpoint POST /auth/register.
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
from passlib.context import CryptContext

from hypothesis import given, settings, strategies as st, HealthCheck

from main import app
from database import Base, get_db
from models import Usuario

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

    # Cria todas as tabelas no banco em memória
    Base.metadata.create_all(bind=engine)

    def override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db

    with TestClient(app) as test_client:
        yield test_client, engine, TestingSessionLocal

    # Limpa o override após o teste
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
# Property 3: Campos obrigatórios vazios retornam 400
# ---------------------------------------------------------------------------

# Feature: biblioteca-web, Property 3: Campos obrigatórios vazios retornam 400
@given(
    nome=st.one_of(st.just(""), st.text(max_size=0), st.text(alphabet=" \t\n", min_size=1)),
    usuario=st.text(min_size=1).filter(lambda s: s.strip() != ""),
    senha=st.text(min_size=1).filter(lambda s: s.strip() != ""),
)
@settings(max_examples=10, suppress_health_check=[HealthCheck.function_scoped_fixture])
def test_nome_vazio_retorna_400(nome, usuario, senha, client):
    test_client, _, session_local = client
    _clear_db(session_local)
    response = _register(test_client, nome=nome, usuario=usuario, senha=senha)
    assert response.status_code == 400


# Feature: biblioteca-web, Property 3: Campos obrigatórios vazios retornam 400
@given(
    nome=st.text(min_size=1).filter(lambda s: s.strip() != ""),
    usuario=st.one_of(st.just(""), st.text(max_size=0), st.text(alphabet=" \t\n", min_size=1)),
    senha=st.text(min_size=1).filter(lambda s: s.strip() != ""),
)
@settings(max_examples=10, suppress_health_check=[HealthCheck.function_scoped_fixture])
def test_usuario_vazio_retorna_400(nome, usuario, senha, client):
    test_client, _, session_local = client
    _clear_db(session_local)
    response = _register(test_client, nome=nome, usuario=usuario, senha=senha)
    assert response.status_code == 400


# Feature: biblioteca-web, Property 3: Campos obrigatórios vazios retornam 400
@given(
    nome=st.text(min_size=1).filter(lambda s: s.strip() != ""),
    usuario=st.text(min_size=1).filter(lambda s: s.strip() != ""),
    senha=st.one_of(st.just(""), st.text(max_size=0), st.text(alphabet=" \t\n", min_size=1)),
)
@settings(max_examples=10, suppress_health_check=[HealthCheck.function_scoped_fixture])
def test_senha_vazia_retorna_400(nome, usuario, senha, client):
    test_client, _, session_local = client
    _clear_db(session_local)
    response = _register(test_client, nome=nome, usuario=usuario, senha=senha)
    assert response.status_code == 400


# ---------------------------------------------------------------------------
# Property 4: Cadastro com dados válidos cria registro persistido
# ---------------------------------------------------------------------------

# Feature: biblioteca-web, Property 4: Cadastro de usuário com dados válidos cria registro persistido
@given(
    nome=st.text(min_size=1, max_size=80).filter(lambda s: s.strip() != ""),
    usuario=st.text(min_size=1, max_size=40, alphabet=st.characters(whitelist_categories=("Lu", "Ll", "Nd"), whitelist_characters="_")).filter(lambda s: s.strip() != ""),
    senha=st.text(min_size=1, max_size=60, alphabet=st.characters(whitelist_categories=("Lu", "Ll", "Nd"), whitelist_characters="!@#$%_-")).filter(lambda s: s.strip() != ""),
)
@settings(max_examples=10, suppress_health_check=[HealthCheck.function_scoped_fixture])
def test_cadastro_valido_persiste_e_autentica(nome, usuario, senha, client):
    test_client, engine, session_local = client
    _clear_db(session_local)
    response = _register(test_client, nome=nome, usuario=usuario, senha=senha)
    assert response.status_code == 201

    # Verifica que o usuário existe no banco
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    db = TestingSessionLocal()
    try:
        db_user = db.query(Usuario).filter(Usuario.usuario == usuario).first()
        assert db_user is not None, "Usuário não encontrado no banco após cadastro"
        assert db_user.nome == nome
        assert db_user.usuario == usuario
    finally:
        db.close()

    # Verifica que o usuário consegue autenticar
    login_response = _login(test_client, usuario=usuario, senha=senha)
    assert login_response.status_code == 200, (
        f"Login falhou após cadastro bem-sucedido: {login_response.json()}"
    )


# ---------------------------------------------------------------------------
# Property 5: Usuário duplicado retorna 409
# ---------------------------------------------------------------------------

# Feature: biblioteca-web, Property 5: Usuário duplicado retorna 409
@given(
    nome=st.text(min_size=1, max_size=80).filter(lambda s: s.strip() != ""),
    usuario=st.text(min_size=1, max_size=40, alphabet=st.characters(whitelist_categories=("Lu", "Ll", "Nd"), whitelist_characters="_")).filter(lambda s: s.strip() != ""),
    senha=st.text(min_size=1, max_size=60, alphabet=st.characters(whitelist_categories=("Lu", "Ll", "Nd"), whitelist_characters="!@#$%_-")).filter(lambda s: s.strip() != ""),
    nome2=st.text(min_size=1, max_size=80).filter(lambda s: s.strip() != ""),
    senha2=st.text(min_size=1, max_size=60, alphabet=st.characters(whitelist_categories=("Lu", "Ll", "Nd"), whitelist_characters="!@#$%_-")).filter(lambda s: s.strip() != ""),
)
@settings(max_examples=10, suppress_health_check=[HealthCheck.function_scoped_fixture])
def test_usuario_duplicado_retorna_409(nome, usuario, senha, nome2, senha2, client):
    test_client, _, session_local = client
    _clear_db(session_local)

    # Primeiro cadastro deve ter sucesso
    first = _register(test_client, nome=nome, usuario=usuario, senha=senha)
    assert first.status_code == 201

    # Segundo cadastro com mesmo `usuario` deve retornar 409
    second = _register(test_client, nome=nome2, usuario=usuario, senha=senha2)
    assert second.status_code == 409


# ---------------------------------------------------------------------------
# Property 6: Senha armazenada como hash bcrypt
# ---------------------------------------------------------------------------

# Feature: biblioteca-web, Property 6: Senha armazenada como hash bcrypt
@given(
    nome=st.text(min_size=1, max_size=80).filter(lambda s: s.strip() != ""),
    usuario=st.text(min_size=1, max_size=40, alphabet=st.characters(whitelist_categories=("Lu", "Ll", "Nd"), whitelist_characters="_")).filter(lambda s: s.strip() != ""),
    senha=st.text(min_size=1, max_size=60, alphabet=st.characters(whitelist_categories=("Lu", "Ll", "Nd"), whitelist_characters="!@#$%_-")).filter(lambda s: s.strip() != ""),
)
@settings(max_examples=10, suppress_health_check=[HealthCheck.function_scoped_fixture])
def test_senha_armazenada_como_hash_bcrypt(nome, usuario, senha, client):
    test_client, engine, session_local = client
    _clear_db(session_local)

    response = _register(test_client, nome=nome, usuario=usuario, senha=senha)
    assert response.status_code == 201

    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    db = TestingSessionLocal()
    try:
        db_user = db.query(Usuario).filter(Usuario.usuario == usuario).first()
        assert db_user is not None

        # A senha armazenada não deve ser igual ao texto plano
        assert db_user.senha != senha, "Senha armazenada em texto plano — não deve acontecer"

        # A senha armazenada deve ser um hash bcrypt válido e verificável
        pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
        assert pwd_context.verify(senha, db_user.senha), (
            "Hash armazenado não é verificável como bcrypt válido para a senha fornecida"
        )
    finally:
        db.close()
