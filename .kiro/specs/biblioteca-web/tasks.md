# Plano de Implementação: biblioteca-web

## Visão Geral

Implementação incremental do sistema de biblioteca: backend FastAPI + MySQL seguido do frontend React. Cada etapa integra ao código anterior, sem código órfão.

## Tarefas

- [x] 1. Configurar estrutura do projeto e banco de dados
  - Criar `backend/` com `main.py`, `database.py`, `models.py`, `schemas.py`
  - Configurar conexão SQLAlchemy + PyMySQL com MySQL
  - Definir modelos ORM: `Usuario`, `Livro`, `Cliente`, `Reservado`
  - Criar script `backend/create_tables.py` que executa `Base.metadata.create_all()`
  - _Requirements: 7.1, 7.2, 7.3, 7.4_

- [x] 2. Implementar autenticação (Auth Router)
  - [x] 2.1 Implementar `POST /auth/register`
    - Criar `backend/routers/auth.py` com endpoint de cadastro
    - Validar campos obrigatórios (nome, usuario, senha não vazios) → 400
    - Verificar unicidade do campo `usuario` → 409
    - Hash da senha com `passlib[bcrypt]` antes de persistir
    - Retornar 201 em sucesso
    - _Requirements: 2.1, 2.2, 2.3, 2.4, 2.5_

  - [x] 2.2 Escrever testes de propriedade para cadastro de usuário
    - **Property 3: Campos obrigatórios vazios retornam 400**
    - **Validates: Requirements 1.6, 2.5**
    - **Property 4: Cadastro com dados válidos cria registro persistido**
    - **Validates: Requirements 2.2**
    - **Property 5: Usuário duplicado retorna 409**
    - **Validates: Requirements 2.3**
    - **Property 6: Senha armazenada como hash bcrypt**
    - **Validates: Requirements 2.4**

  - [x] 2.3 Implementar `POST /auth/login`
    - Verificar credenciais contra banco; retornar 401 se inválidas
    - Gerar JWT com expiração de 8h usando `python-jose`
    - Retornar `{ "access_token": "...", "token_type": "bearer" }`
    - _Requirements: 1.2, 1.3, 1.6_

  - [x] 2.4 Escrever testes de propriedade para login
    - **Property 1: Login com credenciais válidas retorna JWT com expiração de 8h**
    - **Validates: Requirements 1.2**
    - **Property 2: Credenciais inválidas retornam 401**
    - **Validates: Requirements 1.3**

  - [x] 2.5 Implementar middleware JWT (`get_current_user`)
    - Criar `backend/auth_utils.py` com `create_access_token` e `get_current_user`
    - Rejeitar requisições sem header `Authorization`, com token malformado ou expirado → 401
    - _Requirements: 3.5, 4.5, 5.6_

  - [x] 2.6 Escrever testes de propriedade para proteção de endpoints
    - **Property 8: Endpoints protegidos rejeitam requisições sem token válido**
    - **Validates: Requirements 3.5, 4.5, 5.6**

- [x] 3. Checkpoint — Garantir que todos os testes passam
  - Garantir que todos os testes passam, perguntar ao usuário se houver dúvidas.

- [x] 4. Implementar Livros Router
  - [x] 4.1 Implementar `GET /livros` e `POST /livros`
    - Criar `backend/routers/livros.py`
    - `GET /livros`: retornar todos os livros em JSON (requer JWT)
    - `POST /livros`: validar campos obrigatórios → 400; persistir e retornar 201
    - _Requirements: 3.1, 3.2, 3.3, 3.4, 3.5_

  - [x] 4.2 Escrever testes de propriedade para livros
    - **Property 7: Cadastro e listagem de livros são consistentes**
    - **Validates: Requirements 3.2, 3.4**

- [x] 5. Implementar Clientes Router
  - [x] 5.1 Implementar `POST /clientes`
    - Criar `backend/routers/clientes.py`
    - Validar CPF: exatamente 11 dígitos numéricos → 400 se inválido
    - Verificar unicidade do CPF → 409
    - Validar campos obrigatórios → 400
    - Persistir e retornar 201
    - _Requirements: 4.1, 4.2, 4.3, 4.4, 4.5_

  - [x] 5.2 Escrever testes de propriedade para clientes
    - **Property 9: Cadastro de cliente com dados válidos cria registro persistido**
    - **Validates: Requirements 4.1**
    - **Property 10: CPF duplicado retorna 409**
    - **Validates: Requirements 4.2**
    - **Property 11: CPF com formato inválido retorna 400**
    - **Validates: Requirements 4.3**

- [x] 6. Implementar Reservas Router
  - [x] 6.1 Implementar `POST /reservas`
    - Criar `backend/routers/reservas.py`
    - Verificar existência de `livro_id` e `cliente_id` → 404 se não encontrado
    - Validar `data_devolucao > data_reserva` → 400 se inválido
    - Associar `usuario_id` do token JWT autenticado
    - Persistir e retornar 201
    - _Requirements: 5.1, 5.2, 5.3, 5.6, 5.7_

  - [x] 6.2 Escrever testes de propriedade para criação de reservas
    - **Property 12: Criação de reserva associa o usuário autenticado como responsável**
    - **Validates: Requirements 5.1, 5.2**
    - **Property 13: Data de devolução inválida retorna 400**
    - **Validates: Requirements 5.3**
    - **Property 15: Reserva com referências inexistentes retorna 404**
    - **Validates: Requirements 5.7**

  - [x] 6.3 Implementar `GET /reservas`
    - Retornar todas as reservas com JOIN em livros, clientes e usuario
    - Incluir: título do livro, nome do cliente, nome do usuário, datas
    - _Requirements: 5.4, 5.5, 5.6_

  - [x] 6.4 Escrever testes de propriedade para listagem de reservas
    - **Property 14: Listagem de reservas retorna dados relacionados completos**
    - **Validates: Requirements 5.5**

- [x] 7. Checkpoint — Garantir que todos os testes passam
  - Garantir que todos os testes passam, perguntar ao usuário se houver dúvidas.

- [x] 8. Configurar projeto React e roteamento
  - Criar `frontend/` com Vite + React
  - Instalar dependências: `react-router-dom`, `axios`
  - Configurar `App.jsx` com `BrowserRouter` e rotas: `/login`, `/register`, `/livros`, `/clientes`, `/reservas`
  - Implementar `PrivateRoute`: redireciona para `/login` se sem token no `localStorage`
  - Implementar `Layout` com menu de navegação (Livros, Clientes, Reservas)
  - _Requirements: 6.1, 6.2_

- [x] 9. Implementar páginas de autenticação
  - [x] 9.1 Implementar `LoginPage` (`/login`)
    - Formulário com campos `usuario` e `senha`
    - POST para `/auth/login`; armazenar token em `localStorage`
    - Redirecionar para `/livros` em sucesso; exibir erro em falha
    - Link para `/register`
    - _Requirements: 1.1, 1.4, 6.3, 6.4_

  - [x] 9.2 Implementar `RegisterPage` (`/register`)
    - Formulário com campos `nome`, `usuario`, `senha`
    - POST para `/auth/register`; redirecionar para `/login` em sucesso
    - Exibir mensagem de erro retornada pela API
    - _Requirements: 2.1, 6.3, 6.4_

- [x] 10. Implementar páginas protegidas
  - [x] 10.1 Implementar `LivrosPage` (`/livros`)
    - GET `/livros` ao montar o componente; exibir lista com título, autor, corredor
    - Formulário inline para POST `/livros`; atualizar lista em sucesso
    - Exibir mensagens de sucesso e erro
    - _Requirements: 3.1, 3.2, 6.3, 6.4_

  - [x] 10.2 Implementar `ClientesPage` (`/clientes`)
    - Formulário para POST `/clientes` com campos nome, CPF, telefone
    - Exibir mensagens de sucesso e erro retornadas pela API
    - _Requirements: 4.1, 6.3, 6.4_

  - [x] 10.3 Implementar `ReservasPage` (`/reservas`)
    - GET `/reservas` ao montar; exibir lista com título, cliente, responsável, datas
    - Formulário para POST `/reservas` com selects de livro/cliente e campos de data
    - Exibir mensagens de sucesso e erro
    - _Requirements: 5.4, 5.5, 6.3, 6.4_

- [x] 11. Implementar tratamento de token expirado no frontend
  - Interceptor axios (ou wrapper fetch) que detecta 401 em qualquer requisição autenticada
  - Limpar `localStorage` e redirecionar para `/login`
  - _Requirements: 1.5_

- [x] 12. Checkpoint final — Garantir que todos os testes passam
  - Garantir que todos os testes passam, perguntar ao usuário se houver dúvidas.

## Notas

- Tarefas marcadas com `*` são opcionais e podem ser puladas para um MVP mais rápido
- Cada tarefa referencia requisitos específicos para rastreabilidade
- Os testes de propriedade usam `hypothesis` com `@settings(max_examples=100)`
- Os testes de integração usam `pytest` + `TestClient` do FastAPI
- Checkpoints garantem validação incremental a cada etapa
