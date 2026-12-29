# Arquitetura e segurança

## Fluxo

O navegador envia JSON à API FastAPI. O serviço de risco executa regras determinísticas de texto e estrutura de URL, remove indícios duplicados e calcula uma pontuação. A IA opcional recebe o conteúdo e os indícios para gerar uma explicação. A pontuação permanece sob controle das regras.

A API retorna evidências, recomendações e limitações. O repositório grava metadados e hash no SQLite. Comentários de feedback são armazenados conforme enviados e podem conter dados pessoais.

## Camadas

- React e TypeScript apresentam formulário, status e relatório.
- FastAPI valida entradas, limita requisições e fornece a API.
- O motor heurístico examina padrões sem acessar URLs fornecidas.
- O provedor Ollama usa HTTP e valida a estrutura da resposta.
- SQLite utiliza consultas parametrizadas.

## Limites

O sistema não consulta reputação externa, não inspeciona páginas e não comprova autenticidade. As regras podem produzir falsos positivos e negativos. Prompts e validação reduzem riscos de respostas indevidas da IA, sem garantir resistência completa a instruções maliciosas.

O rate limiter é mantido em memória por processo. O hash SHA-256 é um identificador derivado e pode permitir correlação ou tentativa de adivinhação. Proteja o banco e defina retenção antes de uso público. O serviço local escuta apenas em loopback por padrão.

## Execução

No modo padrão, o FastAPI serve o build estático e a API na mesma origem. Em desenvolvimento, o Vite usa um proxy para a API. O Ollama é um serviço separado e opcional.
