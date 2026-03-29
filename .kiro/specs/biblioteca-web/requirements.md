# Documento de Requisitos

## Introdução

Sistema web de biblioteca que permite o gerenciamento de livros, clientes e reservas. O backend é desenvolvido em Python com banco de dados MySQL, e o frontend em React. Funcionários (usuários autenticados) podem cadastrar livros, cadastrar clientes, realizar reservas e consultar o acervo e as reservas ativas.

## Glossário

- **Sistema**: A aplicação web de biblioteca como um todo.
- **API**: O serviço backend desenvolvido em Python que expõe endpoints REST.
- **Frontend**: A interface web desenvolvida em React.
- **Usuário**: Funcionário da biblioteca que possui login e senha para acessar o sistema.
- **Cliente**: Pessoa cadastrada na biblioteca que pode realizar empréstimos de livros.
- **Livro**: Item do acervo da biblioteca identificado por título, autor e corredor.
- **Reserva**: Registro de empréstimo de um livro a um cliente, realizado por um usuário, com data de reserva e data de devolução.
- **Corredor**: Localização física do livro nas estantes da biblioteca.
- **CPF**: Cadastro de Pessoa Física, identificador único do cliente.
- **JWT**: JSON Web Token, utilizado para autenticação stateless entre frontend e API.

---

## Requisitos

### Requisito 1: Autenticação de Usuário

**User Story:** Como funcionário da biblioteca, quero fazer login com meu usuário e senha, para que eu possa acessar as funcionalidades do sistema de forma segura.

#### Critérios de Aceitação

1. THE Frontend SHALL exibir uma tela de login com campos de usuário e senha antes de qualquer acesso às funcionalidades protegidas.
2. WHEN o usuário submete credenciais válidas, THE API SHALL retornar um token JWT com validade de 8 horas.
3. IF o usuário submete credenciais inválidas, THEN THE API SHALL retornar o código HTTP 401 com mensagem de erro descritiva.
4. WHILE o token JWT estiver válido, THE Frontend SHALL permitir acesso às rotas protegidas sem nova autenticação.
5. WHEN o token JWT expirar, THE Frontend SHALL redirecionar o usuário para a tela de login.
6. IF o campo de usuário ou senha for enviado vazio, THEN THE API SHALL retornar o código HTTP 400 com mensagem de erro descritiva.

---

### Requisito 2: Cadastro de Usuário

**User Story:** Como funcionário, quero me cadastrar no sistema, para que eu possa obter acesso às funcionalidades da biblioteca.

#### Critérios de Aceitação

1. THE Frontend SHALL exibir um formulário de cadastro com campos de nome, usuário e senha na tela inicial.
2. WHEN o formulário de cadastro é submetido com dados válidos, THE API SHALL criar o registro do usuário no banco de dados e retornar o código HTTP 201.
3. IF o nome de usuário já existir no banco de dados, THEN THE API SHALL retornar o código HTTP 409 com mensagem informando que o usuário já existe.
4. THE API SHALL armazenar a senha do usuário utilizando hash bcrypt antes de persistir no banco de dados.
5. IF qualquer campo obrigatório do cadastro for enviado vazio, THEN THE API SHALL retornar o código HTTP 400 com mensagem de erro descritiva.

---

### Requisito 3: Gerenciamento de Livros

**User Story:** Como funcionário, quero cadastrar e consultar livros no acervo, para que eu possa manter o inventário da biblioteca atualizado.

#### Critérios de Aceitação

1. WHEN o usuário autenticado acessa a tela inicial pós-login, THE Frontend SHALL exibir a lista de todos os livros cadastrados com título, autor e corredor.
2. WHEN o usuário autenticado submete o formulário de cadastro de livro com título, autor e corredor válidos, THE API SHALL criar o registro do livro e retornar o código HTTP 201.
3. IF qualquer campo obrigatório do livro (título, autor, corredor) for enviado vazio, THEN THE API SHALL retornar o código HTTP 400 com mensagem de erro descritiva.
4. WHEN a API recebe uma requisição GET autenticada para a lista de livros, THE API SHALL retornar todos os livros cadastrados em formato JSON.
5. IF a requisição para listar ou cadastrar livros não contiver token JWT válido, THEN THE API SHALL retornar o código HTTP 401.

---

### Requisito 4: Gerenciamento de Clientes

**User Story:** Como funcionário, quero cadastrar e consultar clientes, para que eu possa associá-los a reservas de livros.

#### Critérios de Aceitação

1. WHEN o usuário autenticado submete o formulário de cadastro de cliente com nome, CPF e telefone válidos, THE API SHALL criar o registro do cliente e retornar o código HTTP 201.
2. IF o CPF informado já existir no banco de dados, THEN THE API SHALL retornar o código HTTP 409 com mensagem informando que o cliente já está cadastrado.
3. IF o CPF informado não contiver exatamente 11 dígitos numéricos, THEN THE API SHALL retornar o código HTTP 400 com mensagem de erro descritiva.
4. IF qualquer campo obrigatório do cliente (nome, CPF, telefone) for enviado vazio, THEN THE API SHALL retornar o código HTTP 400 com mensagem de erro descritiva.
5. IF a requisição para cadastrar cliente não contiver token JWT válido, THEN THE API SHALL retornar o código HTTP 401.

---

### Requisito 5: Gerenciamento de Reservas

**User Story:** Como funcionário, quero registrar a reserva de um livro para um cliente, para que eu possa controlar os empréstimos da biblioteca.

#### Critérios de Aceitação

1. WHEN o usuário autenticado submete uma reserva com livro, cliente, data de reserva e data de devolução válidos, THE API SHALL criar o registro da reserva associando o livro, o cliente e o usuário autenticado, retornando o código HTTP 201.
2. THE API SHALL registrar automaticamente o usuário autenticado como responsável pela reserva no momento da criação.
3. IF a data de devolução for anterior ou igual à data de reserva, THEN THE API SHALL retornar o código HTTP 400 com mensagem de erro descritiva.
4. WHEN o usuário autenticado acessa a lista de reservas, THE Frontend SHALL exibir todas as reservas com título do livro, nome do cliente, nome do funcionário responsável, data de reserva e data de devolução.
5. WHEN a API recebe uma requisição GET autenticada para a lista de reservas, THE API SHALL retornar todas as reservas em formato JSON com os dados relacionados de livro, cliente e usuário.
6. IF a requisição para criar ou listar reservas não contiver token JWT válido, THEN THE API SHALL retornar o código HTTP 401.
7. IF o livro ou o cliente referenciado na reserva não existir no banco de dados, THEN THE API SHALL retornar o código HTTP 404 com mensagem de erro descritiva.

---

### Requisito 6: Navegação e Interface

**User Story:** Como funcionário autenticado, quero navegar entre as seções do sistema de forma intuitiva, para que eu possa acessar rapidamente qualquer funcionalidade.

#### Critérios de Aceitação

1. WHILE o usuário estiver autenticado, THE Frontend SHALL exibir um menu de navegação com acesso a: lista de livros, reservar livro, lista de reservas, cadastrar livro e cadastrar cliente.
2. WHEN o usuário não autenticado tenta acessar qualquer rota protegida, THE Frontend SHALL redirecionar para a tela de login.
3. THE Frontend SHALL exibir mensagens de sucesso após operações de cadastro e reserva concluídas com êxito.
4. IF a API retornar um erro em qualquer operação, THEN THE Frontend SHALL exibir a mensagem de erro retornada pela API ao usuário.

---

### Requisito 7: Persistência de Dados

**User Story:** Como sistema, quero persistir todos os dados em banco de dados relacional, para que as informações sejam mantidas entre sessões.

#### Critérios de Aceitação

1. THE API SHALL utilizar um banco de dados MySQL com as tabelas: `usuario`, `livros`, `clientes` e `reservado`.
2. THE API SHALL garantir que a tabela `reservado` possua chaves estrangeiras referenciando `livros`, `usuario` e `clientes`.
3. THE API SHALL garantir que o campo `cpf` na tabela `clientes` seja único.
4. THE API SHALL garantir que o campo `usuario` na tabela `usuario` seja único.
