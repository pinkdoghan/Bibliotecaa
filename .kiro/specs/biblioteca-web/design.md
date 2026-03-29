# Design Document — biblioteca-web

## Overview

Sistema web de biblioteca com backend Python (FastAPI) + MySQL e frontend React. Funcionários autenticados via JWT podem gerenciar livros, clientes e reservas. A autenticação é stateless (JWT com validade de 8h), senhas armazenadas com bcrypt.

Fluxo principal:
1. Funcionário faz login → recebe JWT
2. Frontend armazena o token e o inclui em todas as requisições protegidas
3. Funcionário gerencia livros, clientes e reservas via interface React

---

## Architecture

```mermaid
graph TD
    subgraph Frontend [React SPA]
        A[Tela de Login / Cadastro]
        B[Menu de Navegação]
        C[Livros]
        D[Clientes]
        E[Reservas]
    end

    subgraph Backend [FastAPI]
        F[Auth Router /auth]
        G[Livros Router /livros]
        H[Clientes Router /clientes]
        I[Reservas Router /reservas]
        J[JWT Middleware]
    end

    subgraph DB [MySQL]
        K[(usuario)]
        L[(livros)]
        M[(clientes)]
        N[(reservado)]
    end

    A -->|POST /auth/login| F
    A -->|POST /auth/register| F
    B --> C & D & E
    C -->|GET/POST /livros| G
    D -->|POST /clientes| H
    E -->|GET/POST /reservas| I

    F --> K
    G --> L
    H --> M
    I --> N

    J -.->|valida token| G & H & I
```

Decisões de design:
- **FastAPI** em vez de Flask: validação automática via Pydantic, suporte nativo a async, documentação OpenAPI gerada automaticamente.
- **JWT stateless**: sem sessão no servidor, escalável horizontalmente.
- **bcrypt** via `passlib`: padrão seguro para hash de senhas.
- **SQLAlchemy ORM** + **PyMySQL**: abstração do banco com suporte a migrations futuras.

---

## Components and Interfaces

### Backend

#### Auth Router (`/auth`)

| Método | Endpoint | Descrição |
|--------|----------|-----------|
| POST | `/auth/register` | Cadastra novo usuário |
| POST | `/auth/login` | Autentica e retorna JWT |

**POST /auth/register** — Body:
```json
{ "nome": "string", "usuario": "string", "senha": "string" }
```
Respostas: `201 Created` | `400 Bad Request` | `409 Conflict`

**POST /auth/login** — Body:
```json
{ "usuario": "string", "senha": "string" }
```
Respostas: `200 OK` com `{ "access_token": "...", "token_type": "bearer" }` | `400` | `401`

---

#### Livros Router (`/livros`) — requer JWT

| Método | Endpoint | Descrição |
|--------|----------|-----------|
| GET | `/livros` | Lista todos os livros |
| POST | `/livros` | Cadastra novo livro |

**POST /livros** — Body:
```json
{ "titulo": "string", "autor": "string", "corredor": "string" }
```
Respostas: `201 Created` | `400` | `401`

---

#### Clientes Router (`/clientes`) — requer JWT

| Método | Endpoint | Descrição |
|--------|----------|-----------|
| POST | `/clientes` | Cadastra novo cliente |

**POST /clientes** — Body:
```json
{ "nome": "string", "cpf": "string", "telefone": "string" }
```
Respostas: `201 Created` | `400` | `401` | `409`

---

#### Reservas Router (`/reservas`) — requer JWT

| Método | Endpoint | Descrição |
|--------|----------|-----------|
| GET | `/reservas` | Lista todas as reservas com dados relacionados |
| POST | `/reservas` | Cria nova reserva |

**POST /reservas** — Body:
```json
{
  "livro_id": "integer",
  "cliente_id": "integer",
  "data_reserva": "date (YYYY-MM-DD)",
  "data_devolucao": "date (YYYY-MM-DD)"
}
```
Respostas: `201 Created` | `400` | `401` | `404`

---

### Frontend (React)

Componentes principais:

| Componente | Rota | Descrição |
|------------|------|-----------|
| `LoginPage` | `/login` | Formulário de login e link para cadastro |
| `RegisterPage` | `/register` | Formulário de cadastro de usuário |
| `Layout` | — | Menu de navegação (wrapper das rotas protegidas) |
| `LivrosPage` | `/livros` | Lista de livros + formulário de cadastro |
| `ClientesPage` | `/clientes` | Formulário de cadastro de cliente |
| `ReservasPage` | `/reservas` | Lista de reservas + formulário de nova reserva |
| `PrivateRoute` | — | HOC que redireciona para `/login` se sem token |

**Gerenciamento de token**: armazenado em `localStorage`, incluído via header `Authorization: Bearer <token>` em todas as requisições protegidas. Expiração verificada no frontend antes de cada navegação.

---

## Data Models

### Tabela `usuario`

```sql
CREATE TABLE usuario (
    id       INT AUTO_INCREMENT PRIMARY KEY,
    nome     VARCHAR(100) NOT NULL,
    usuario  VARCHAR(50)  NOT NULL UNIQUE,
    senha    VARCHAR(255) NOT NULL  -- hash bcrypt
);
```

### Tabela `livros`

```sql
CREATE TABLE livros (
    id       INT AUTO_INCREMENT PRIMARY KEY,
    titulo   VARCHAR(200) NOT NULL,
    autor    VARCHAR(100) NOT NULL,
    corredor VARCHAR(50)  NOT NULL
);
```

### Tabela `clientes`

```sql
CREATE TABLE clientes (
    id        INT AUTO_INCREMENT PRIMARY KEY,
    nome      VARCHAR(100) NOT NULL,
    cpf       CHAR(11)     NOT NULL UNIQUE,
    telefone  VARCHAR(20)  NOT NULL
);
```

### Tabela `reservado`

```sql
CREATE TABLE reservado (
    id             INT AUTO_INCREMENT PRIMARY KEY,
    livro_id       INT  NOT NULL,
    cliente_id     INT  NOT NULL,
    usuario_id     INT  NOT NULL,
    data_reserva   DATE NOT NULL,
    data_devolucao DATE NOT NULL,
    CONSTRAINT fk_livro    FOREIGN KEY (livro_id)   REFERENCES livros(id),
    CONSTRAINT fk_cliente  FOREIGN KEY (cliente_id) REFERENCES clientes(id),
    CONSTRAINT fk_usuario  FOREIGN KEY (usuario_id) REFERENCES usuario(id)
);
```

### Modelos Pydantic (FastAPI)

```python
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
    cpf: str  # validado: exatamente 11 dígitos numéricos
    telefone: str

class ReservaCreate(BaseModel):
    livro_id: int
    cliente_id: int
    data_reserva: date
    data_devolucao: date  # deve ser > data_reserva
```

---

## Correctness Properties

*A property is a characteristic or behavior that should hold true across all valid executions of a system — essentially, a formal statement about what the system should do. Properties serve as the bridge between human-readable specifications and machine-verifiable correctness guarantees.*

### Property 1: Login com credenciais válidas retorna JWT com expiração de 8 horas

*Para qualquer* usuário cadastrado no sistema, ao submeter suas credenciais corretas no endpoint de login, o token JWT retornado deve ter expiração de exatamente 8 horas a partir do momento da emissão.

**Validates: Requirements 1.2**

---

### Property 2: Credenciais inválidas retornam 401

*Para qualquer* par (usuário, senha) que não corresponda a um registro válido no banco de dados, a API deve retornar HTTP 401.

**Validates: Requirements 1.3**

---

### Property 3: Campos obrigatórios vazios retornam 400

*Para qualquer* requisição de login, cadastro de usuário, cadastro de livro ou cadastro de cliente onde ao menos um campo obrigatório esteja vazio ou ausente, a API deve retornar HTTP 400 com mensagem de erro descritiva.

**Validates: Requirements 1.6, 2.5, 3.3, 4.4**

---

### Property 4: Cadastro de usuário com dados válidos cria registro persistido

*Para qualquer* conjunto de dados válidos de usuário (nome, usuario, senha não vazios e usuario único), após o cadastro bem-sucedido (HTTP 201), o usuário deve existir no banco de dados e ser capaz de autenticar com as credenciais fornecidas.

**Validates: Requirements 2.2**

---

### Property 5: Usuário duplicado retorna 409

*Para qualquer* usuário já cadastrado no sistema, tentar cadastrar outro usuário com o mesmo valor no campo `usuario` deve retornar HTTP 409.

**Validates: Requirements 2.3**

---

### Property 6: Senha armazenada como hash bcrypt

*Para qualquer* usuário cadastrado, o valor armazenado no campo `senha` no banco de dados não deve ser igual à senha em texto plano fornecida no cadastro, e deve ser verificável como um hash bcrypt válido.

**Validates: Requirements 2.4**

---

### Property 7: Cadastro e listagem de livros são consistentes

*Para qualquer* conjunto de N livros com dados válidos cadastrados via POST /livros, a requisição GET /livros deve retornar uma lista contendo todos esses N livros com seus dados corretos (título, autor, corredor).

**Validates: Requirements 3.2, 3.4**

---

### Property 8: Endpoints protegidos rejeitam requisições sem token válido

*Para qualquer* endpoint protegido (livros, clientes, reservas), uma requisição sem header `Authorization`, com token malformado ou com token expirado deve retornar HTTP 401.

**Validates: Requirements 3.5, 4.5, 5.6**

---

### Property 9: Cadastro de cliente com dados válidos cria registro persistido

*Para qualquer* conjunto de dados válidos de cliente (nome, CPF de 11 dígitos numéricos únicos, telefone não vazio), após o cadastro bem-sucedido (HTTP 201), o cliente deve existir no banco de dados.

**Validates: Requirements 4.1**

---

### Property 10: CPF duplicado retorna 409

*Para qualquer* cliente já cadastrado no sistema, tentar cadastrar outro cliente com o mesmo CPF deve retornar HTTP 409.

**Validates: Requirements 4.2**

---

### Property 11: CPF com formato inválido retorna 400

*Para qualquer* string que não seja composta por exatamente 11 dígitos numéricos (ex: strings com letras, com menos ou mais de 11 caracteres, com pontuação), a API deve retornar HTTP 400 ao tentar cadastrar um cliente.

**Validates: Requirements 4.3**

---

### Property 12: Criação de reserva associa o usuário autenticado como responsável

*Para qualquer* reserva criada com dados válidos por um usuário autenticado, o campo `usuario_id` da reserva persistida deve corresponder ao ID do usuário cujo token JWT foi utilizado na requisição.

**Validates: Requirements 5.1, 5.2**

---

### Property 13: Data de devolução inválida retorna 400

*Para qualquer* par de datas onde `data_devolucao` seja anterior ou igual a `data_reserva`, a API deve retornar HTTP 400 ao tentar criar uma reserva.

**Validates: Requirements 5.3**

---

### Property 14: Listagem de reservas retorna dados relacionados completos

*Para qualquer* conjunto de N reservas cadastradas, a requisição GET /reservas deve retornar todas as N reservas, cada uma contendo os dados do livro (título), do cliente (nome) e do usuário responsável (nome), além das datas de reserva e devolução.

**Validates: Requirements 5.5**

---

### Property 15: Reserva com referências inexistentes retorna 404

*Para qualquer* requisição de criação de reserva onde `livro_id` ou `cliente_id` não corresponda a um registro existente no banco de dados, a API deve retornar HTTP 404 com mensagem de erro descritiva.

**Validates: Requirements 5.7**

---

## Error Handling

### Backend (FastAPI)

| Situação | HTTP Status | Resposta |
|----------|-------------|----------|
| Campo obrigatório vazio/ausente | 400 | `{ "detail": "<campo> é obrigatório" }` |
| CPF com formato inválido | 400 | `{ "detail": "CPF deve conter exatamente 11 dígitos numéricos" }` |
| Data de devolução inválida | 400 | `{ "detail": "Data de devolução deve ser posterior à data de reserva" }` |
| Credenciais inválidas | 401 | `{ "detail": "Usuário ou senha inválidos" }` |
| Token ausente ou inválido | 401 | `{ "detail": "Token de autenticação inválido ou ausente" }` |
| Token expirado | 401 | `{ "detail": "Token expirado" }` |
| Usuário já existe | 409 | `{ "detail": "Nome de usuário já está em uso" }` |
| CPF já cadastrado | 409 | `{ "detail": "Cliente com este CPF já está cadastrado" }` |
| Livro ou cliente não encontrado | 404 | `{ "detail": "Livro/Cliente não encontrado" }` |
| Erro interno | 500 | `{ "detail": "Erro interno do servidor" }` |

Todas as respostas de erro seguem o formato padrão do FastAPI: `{ "detail": "mensagem" }`.

### Frontend (React)

- Erros da API são capturados no bloco `catch` das chamadas `fetch`/`axios` e exibidos como mensagens de feedback ao usuário.
- Token expirado (401 em qualquer requisição autenticada) → limpa localStorage e redireciona para `/login`.
- Erros de rede (sem resposta da API) → exibe mensagem genérica de "Erro de conexão".

---

## Testing Strategy

### Abordagem Dual

O projeto utiliza dois tipos complementares de testes:

- **Testes unitários/de integração**: verificam exemplos específicos, casos de borda e condições de erro.
- **Testes de propriedade (PBT)**: verificam propriedades universais com entradas geradas aleatoriamente.

### Testes de Propriedade (Property-Based Testing)

**Biblioteca**: [`hypothesis`](https://hypothesis.readthedocs.io/) (Python) para o backend FastAPI.

**Configuração**: cada teste de propriedade deve executar no mínimo 100 iterações (`@settings(max_examples=100)`).

**Formato de tag obrigatório** em cada teste:
```
# Feature: biblioteca-web, Property <N>: <texto da propriedade>
```

Cada propriedade do design deve ser implementada por **um único** teste de propriedade.

Exemplo de estrutura:

```python
from hypothesis import given, settings, strategies as st

# Feature: biblioteca-web, Property 11: CPF com formato inválido retorna 400
@given(cpf=st.one_of(
    st.text(min_size=1, max_size=10),   # menos de 11 chars
    st.text(min_size=12),               # mais de 11 chars
    st.from_regex(r'[^\d]{1,11}')       # com não-dígitos
))
@settings(max_examples=100)
def test_cpf_invalido_retorna_400(cpf, client, auth_token):
    response = client.post("/clientes", json={...}, headers={"Authorization": f"Bearer {auth_token}"})
    assert response.status_code == 400
```

### Testes Unitários / Integração

Focados em:
- Exemplos concretos de fluxos completos (login → cadastro → reserva)
- Casos de borda específicos (CPF com 11 letras, datas iguais)
- Integração entre componentes (JWT middleware + routers)

Evitar duplicar cobertura já garantida pelos testes de propriedade.

**Biblioteca**: `pytest` + `httpx` (TestClient do FastAPI) para o backend.

### Cobertura por Requisito

| Requisito | Tipo de Teste | Propriedade |
|-----------|---------------|-------------|
| 1.2 | Property | P1 |
| 1.3 | Property | P2 |
| 1.6 | Property | P3 |
| 2.2 | Property | P4 |
| 2.3 | Property | P5 |
| 2.4 | Property | P6 |
| 3.2, 3.4 | Property | P7 |
| 3.5, 4.5, 5.6 | Property | P8 |
| 4.1 | Property | P9 |
| 4.2 | Property | P10 |
| 4.3 | Property | P11 |
| 5.1, 5.2 | Property | P12 |
| 5.3 | Property | P13 |
| 5.5 | Property | P14 |
| 5.7 | Property | P15 |
| 1.1, 1.4, 1.5, 2.1, 3.1, 5.4, 6.x, 7.x | Unit/Manual | — |
