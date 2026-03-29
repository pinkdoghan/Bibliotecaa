# 🏛️ Agente UX/UI — Sistema de Biblioteca

> Designer especialista em interfaces para sistemas de gerenciamento de acervo bibliotecário.

---

## Visão Geral

O **Agente UX/UI de Biblioteca** é uma ferramenta interativa (arquivo HTML) que utiliza a API da Anthropic para gerar designs, especificações e protótipos de telas para sistemas de biblioteca. O funcionário descreve o que precisa e o agente entrega o design completo com código HTML/CSS pronto.

---

## Funcionalidades

### Modos de geração

| Modo | Descrição |
|------|-----------|
| 🖼 **Wireframe + Spec** | Especificação técnica UX completa + protótipo visual renderizado |
| ⚡ **Protótipo HTML** | Tela de alta fidelidade com dados fictícios realísticos |
| 📋 **Apenas especificação** | Estrutura técnica detalhada sem preview visual |

### Contextos de tela (sidebar)

| Contexto | Descrição |
|----------|-----------|
| 📊 **Dashboard** | Visão geral do acervo, disponibilidade, alertas e atividade recente |
| 📚 **Acervo de livros** | Listagem, busca, filtros e status de disponibilidade |
| ➕ **Cadastro de livro** | Formulário para cadastrar novos títulos |
| 🔖 **Reservas & Empréstimos** | Clientes, datas de retirada/devolução, devoluções pendentes |
| 👥 **Clientes** | Cadastro e histórico de leitores |

---

## O que o agente entrega por geração

Para cada solicitação, o agente gera um JSON estruturado com:

- **Título e descrição** da tela ou componente
- **Insights de UX** específicos para o contexto de biblioteca
- **Lista de componentes** com descrição de cada um
- **Paleta de cores** com swatches visuais e indicação de uso
- **Tipografia** recomendada
- **Interações** previstas (hover, click, transições)
- **Acessibilidade** — checklist de boas práticas
- **Preview visual** — protótipo renderizado em iframe com dados fictícios

---

## Como usar

1. Abra o arquivo `agente-uxui-biblioteca.html` no navegador
2. **Selecione o contexto** na sidebar esquerda (ex: Dashboard, Acervo, Reservas…)
3. **Escolha o modo** de geração (Wireframe, Protótipo ou Spec)
4. **Descreva** o que deseja na caixa de texto — ou clique em um dos chips de sugestão
5. Pressione **Enter** ou clique no botão de envio
6. O agente retorna o design completo com especificação e preview

### Exemplos de prompts

```
Criar dashboard principal com métricas de livros disponíveis e empréstimos vencidos
```
```
Tela de listagem do acervo com filtro por categoria e indicador de disponibilidade
```
```
Formulário de cadastro de livro com upload de capa
```
```
Painel de reservas ativas com countdown de data de devolução
```
```
Proposta de paleta de cores profissional para o sistema
```

---

## Estrutura técnica

```
agente-uxui-biblioteca.html
│
├── Header — nome do agente + status de conexão
├── Sidebar — contextos pré-configurados + histórico da sessão
├── Área de chat
│   ├── Mensagens do usuário
│   └── Respostas do agente (spec + preview iframe)
└── Input — seletor de modo + campo de texto + envio
```

### API utilizada

- **Modelo:** `claude-sonnet-4-20250514`
- **Endpoint:** `https://api.anthropic.com/v1/messages`
- **Max tokens:** 3000 por resposta
- **Saída:** JSON estruturado com especificação + HTML do preview

### System prompt

O agente é instruído com:
- Contexto da tela selecionada na sidebar
- Modo de resposta escolhido
- Instrução para retornar JSON puro (sem markdown) com campos definidos

---

## Estética do sistema de biblioteca gerado

O agente cria interfaces com a seguinte identidade visual:

- **Fundo:** `#0f0e0c` — preto quente
- **Superfícies:** `#1a1814` / `#211f1a`
- **Accent:** `#c9a84c` — dourado bibliográfico
- **Texto principal:** `#e8dfc8` — creme
- **Status disponível:** `#4caf7a` — verde
- **Status indisponível:** `#e05050` — vermelho
- **Tipografia:** Playfair Display (títulos) + DM Sans (corpo)

---

## Telas do sistema de biblioteca

### Dashboard
- Total de livros no acervo
- Livros disponíveis vs. emprestados
- Reservas ativas
- Empréstimos com devolução vencida
- Atividade recente (últimas transações)

### Acervo
- Tabela com capa, título, autor, categoria, exemplares e status
- Filtros por categoria, status e disponibilidade
- Busca por título, autor ou ISBN
- Ações: ver detalhes, editar, reservar

### Cadastro de livro
- Título, autor, ISBN, editora, ano de publicação
- Categoria e subcategoria
- Número de exemplares
- Upload de capa
- Sinopse

### Reservas & Empréstimos
- Lista de reservas ativas com cliente, livro e data
- Empréstimos em andamento com prazo de devolução
- Devoluções pendentes e vencidas
- Ações: confirmar retirada, registrar devolução, renovar prazo

### Clientes
- Cadastro com nome, CPF, contato e endereço
- Histórico de empréstimos
- Reservas ativas
- Status da conta (ativo, bloqueado, com pendências)

---

## Requisitos

- Navegador moderno (Chrome, Firefox, Edge, Safari)
- Conexão com a internet (para Google Fonts e API Anthropic)
- Chave de API Anthropic configurada no projeto (a chave é injetada automaticamente pelo ambiente Claude.ai)

---

*Gerado pelo Agente UX/UI de Biblioteca — Anthropic Claude*
