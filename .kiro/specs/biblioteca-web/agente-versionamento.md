# ⎇ Agente de Versionamento — Sistema de Biblioteca

> Controle completo de versões para telas/designs, código-fonte e documentação, com IA integrada para análise e geração de changelogs.

---

## Identidade Git configurada

| Campo | Valor |
|-------|-------|
| **git name** | Ana Júlia |
| **git email** | anajramaral@gmail.com |

Todos os commits, versões criadas e restaurações usam essa identidade automaticamente. No histórico, os commits da Ana Júlia são destacados visualmente com badge **você**.

---

## Visão Geral

O **Agente de Versionamento** é uma ferramenta interativa (arquivo HTML standalone) que oferece controle de versões completo para todos os artefatos do sistema de biblioteca: designs de telas, código HTML/CSS/JS e documentação/specs. Integra a API da Anthropic para análises inteligentes.

---

## Funcionalidades

### 📋 Histórico de commits

Visualização cronológica de todos os commits com:

| Campo | Descrição |
|-------|-----------|
| Tipo | 🎨 Design · 💻 Código · 📄 Doc · 🔧 Fix |
| Hash | Identificador curto do commit |
| Mensagem | Descrição da mudança |
| Autor | Responsável — commits da Ana Júlia aparecem destacados em azul com badge **você** |
| Adições / remoções | Linhas `+` adicionadas e `-` removidas |
| Comentário | Nota opcional vinculada ao commit |
| Versão | A qual release o commit pertence |

**Filtros disponíveis:** Todos · Design · Código · Docs · Fix

---

### ⟷ Diff — Comparação de arquivos

Visualização linha a linha das diferenças entre duas versões, no estilo GitHub:

- Linhas adicionadas em **verde** com prefixo `+`
- Linhas removidas em **vermelho** com prefixo `-`
- Contexto neutro para orientação
- Suporte a diff de arquivos de design (HTML), código (JS) e documentação (Markdown)
- Seletor de versão base e versão alvo
- Resumo automático de adições e remoções totais

---

### ⊞ Comparar — Lado a lado

Comparação estrutural entre duas versões completas:

| Categoria | O que é comparado |
|-----------|-------------------|
| Telas | Quais telas existem em cada versão |
| Componentes | Componentes adicionados, removidos ou alterados |
| Documentação | Specs e guias presentes em cada versão |
| Paleta de cores | Tokens de cor definidos |

Itens **removidos** aparecem em vermelho tachado na coluna da esquerda.
Itens **adicionados** aparecem em verde na coluna da direita.

---

### ✦ IA — Agente inteligente

Assistente com IA (Claude) especializado em versionamento, ciente de que o usuário é **Ana Júlia (anajramaral@gmail.com)**:

**Capacidades:**

- Gerar changelogs automáticos no formato `Added / Changed / Fixed / Removed`
- Sugerir a próxima versão semântica (major / minor / patch) com base nas mudanças
- Analisar impacto de mudanças (breaking changes, compatibilidade)
- Resumir o histórico do projeto em linguagem natural
- Responder dúvidas sobre diffs e versões específicas

**Chips de sugestão rápida:**

```
📝 Gerar changelog da v2.1.0
🔍 Analisar impacto das mudanças
📌 Sugerir próxima versão semântica
⚠️ Verificar breaking changes
📋 Resumir histórico do projeto
```

---

### + Nova versão

Modal para criar uma nova release com os campos:

| Campo | Descrição |
|-------|-----------|
| Número | ex: `v2.2.0` (semver recomendado) |
| Tipo | 🟢 Latest · 🔵 Stable · 🟡 Draft |
| Título | Nome descritivo da versão |
| Descrição | Release notes / o que mudou |
| Tipo de mudança | Design · Código · Documentação · Fix |

> **Autora preenchida automaticamente:** Ana Júlia — não é necessário informar manualmente.

---

### ↺ Restaurar versão

**Como restaurar:** clique duas vezes em qualquer versão na sidebar.

Um banner de confirmação aparece com:
- Identificação da versão alvo
- Botão **Confirmar restauração** — cria um novo commit do tipo `Draft` com base na versão selecionada (não destrói o histórico)
- Botão **Cancelar**

> A restauração é não-destrutiva: o histórico existente é preservado e um novo commit de restore é adicionado ao topo, assinado como **Ana Júlia**.

---

## Estrutura da interface

```
agente-versionamento.html
│
├── Topbar
│   ├── Logo + nome do repositório
│   ├── Abas: Histórico · Diff · Comparar · IA
│   └── Identidade Git: Ana Júlia · anajramaral@gmail.com
│       + Botões: Nova versão · Publicar
│
├── Banner de restauração (condicional)
│
├── Sidebar — lista de versões
│   └── tag · badge (latest/stable/draft) · título · data · autor · +/- stats
│
└── Área de conteúdo (4 painéis alternáveis)
    ├── Histórico — commits agrupados por data com filtro por tipo
    ├── Diff — visualização linha a linha com seletor de versões
    ├── Comparar — grade lado a lado com destaques de diferença
    └── IA — chat com agente Claude especializado
```

---

## Tipos de artefato suportados

| Tipo | Exemplos | Ícone |
|------|----------|-------|
| Design | Telas HTML, componentes visuais, protótipos | 🎨 |
| Código | JavaScript, lógica de negócio, integrações | 💻 |
| Documentação | Specs UX, guias, READMEs, changelogs | 📄 |
| Fix | Correções de bugs, ajustes de layout, hotfixes | 🔧 |

---

## Versões de exemplo incluídas

| Versão | Badge | Título | Autora | Data |
|--------|-------|--------|--------|------|
| v2.1.0 | 🟢 latest | Dashboard redesenhado | **Ana Júlia** | 2025-03-28 |
| v2.0.0 | 🔵 stable | Módulo de reservas | Carlos Melo | 2025-03-15 |
| v1.2.0 | 🔵 stable | Busca avançada no acervo | **Ana Júlia** | 2025-02-20 |
| v1.1.0 | 🔵 stable | Filtros por categoria | Pedro Souza | 2025-02-01 |
| v1.0.0 | 🔵 stable | Versão inicial | Carlos Melo | 2025-01-10 |

---

## Fluxo de trabalho recomendado

```
1. Fazer alteração (design, código ou doc)
        ↓
2. Abrir "Histórico" → verificar seus commits (destacados em azul)
        ↓
3. Abrir "Diff" → revisar o que mudou linha a linha
        ↓
4. Abrir "IA" → pedir geração de changelog automático
        ↓
5. Criar nova versão com "+ Nova versão" (autora preenchida automaticamente)
        ↓
6. Clicar "↑ Publicar" → o agente IA orienta os próximos passos
```

---

## Convenção de versionamento (semver)

| Tipo de mudança | Incremento | Exemplo |
|-----------------|-----------|---------|
| Nova funcionalidade grande / redesign | **major** | v1.x.x → v2.0.0 |
| Nova tela, componente ou feature | **minor** | v2.1.x → v2.2.0 |
| Correção de bug ou ajuste pequeno | **patch** | v2.1.0 → v2.1.1 |

---

## Requisitos técnicos

- Navegador moderno (Chrome, Firefox, Edge, Safari)
- Conexão com a internet (Google Fonts + API Anthropic para o painel IA)
- Chave de API Anthropic (injetada automaticamente no ambiente Claude.ai)
- Sem dependências externas — arquivo HTML único, zero instalação

---

*Agente de Versionamento — Sistema de Biblioteca · Ana Júlia · anajramaral@gmail.com · powered by Anthropic Claude*
