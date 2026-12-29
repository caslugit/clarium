# Projeto Forbes — Arquitetura e Segurança

## Visão Geral

Plataforma inteligente de prevenção de crimes digitais voltada a usuários sem conhecimento técnico, operando com **orçamento R$ 0** (processamento 100% local e tecnologias abertas).

## Camadas

1. **Frontend (`frontend/`)**: React + TypeScript + Vite. Escapa saídas por padrão contra XSS e apresenta relatórios claros com nível de risco, evidências, limitações e recomendações.
2. **Backend (`backend/app/api/`)**: FastAPI com validação estrita via Pydantic, rate limiting em memória, limite de payload, headers CSP e tratamento seguro de exceções.
3. **Motor Heurístico (`backend/app/heuristic/`)**: Python puro, 100% passivo (sem requisições HTTP ou DNS ativo para alvos do usuário). Identifica indícios em URLs e textos.
4. **Motor de IA (`backend/app/ai/`)**: Abstração `LLMProvider` conectada ao Ollama local (`127.0.0.1:11434`), com proteção contra *Prompt Injection* e degradação graciosa.
5. **Persistência (`backend/app/db/`)**: SQLite com consultas parametrizadas, armazenando apenas metadados anonimizados (hash SHA-256) e feedback para curadoria humana.

## Princípios de Segurança

- **Análise Passiva**: Nenhuma URL fornecida pelo usuário é acessada pelo servidor (previne SSRF).
- **IA como Copiloto**: A classificação de risco é determinística e baseada em evidências; a IA não decide o risco sozinha nem executa comandos.
- **Ausência de Indícios != Segurança**: O relatório sempre informa as limitações da análise.
