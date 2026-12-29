# Clarium

Plataforma educativa de prevenção de golpes digitais, anteriormente chamada Projeto Forbes nos arquivos e prefixos de configuração. Analisa mensagens e URLs de forma passiva e apresenta indícios, pontuação, orientações e limitações em português.

## Iniciar no Windows

Pré-requisitos são Python 3.10 ou superior, Node.js com npm e, opcionalmente, Ollama. Use versões de Python e Node compatíveis com as dependências instaladas.

Na pasta do projeto, execute

```powershell
.\start.bat
```

Na primeira execução, o script cria o ambiente virtual do backend e instala dependências ausentes. Em seguida compila a interface e inicia o servidor em http://127.0.0.1:8000. O navegador abre automaticamente. Use Ctrl+C para encerrar.

Se a porta estiver ocupada

```powershell
.\start.bat --port 8001
```

Use `--no-browser` para não abrir o navegador. O iniciador não encerra processos de terceiros. A interface compilada e a API compartilham a mesma porta. A compilação é refeita a cada início para incorporar alterações.

## IA local opcional

Ollama oferece a API HTTP local. Qwen e Llama são modelos que podem ser executados nele. Não é necessária chave de API para esse modo. A classificação vem das regras locais e funciona mesmo sem Ollama.

Com o Ollama instalado e em execução, baixe um modelo

```powershell
ollama pull qwen2.5:3b
```

Para usar Llama, por exemplo

```powershell
ollama pull llama3.2:3b
```

Copie `backend/.env.example` para `backend/.env` e altere `FORBES_OLLAMA_MODEL` para o nome escolhido. O endereço padrão é `http://127.0.0.1:11434`. Reinicie o Clarium após mudar a configuração. A interface informa se o serviço e o modelo estão disponíveis. A primeira resposta pode demorar por causa do carregamento do modelo. Ajuste o timeout se necessário.

O projeto não integra APIs comerciais de Llama ou Qwen. Não coloque chaves em arquivos do frontend. Se uma integração remota for adicionada, será necessário avaliar privacidade e configurar credenciais no servidor.

## Como funciona

1. O React com TypeScript envia o conteúdo à API FastAPI.
2. O motor Python examina padrões de texto e estrutura de URLs sem visitar os links.
3. As regras calculam o nível de risco. Opcionalmente o Ollama produz uma explicação contextual.
4. O SQLite registra identificador, hash SHA-256 do conteúdo, canal, pontuação, códigos de indícios, versão das regras e disponibilidade da IA. O feedback opcional pode incluir texto fornecido pelo usuário.

O hash não garante anonimato. Evite inserir senhas, dados pessoais ou outros segredos. Se configurar um Ollama remoto, o conteúdo será enviado ao endereço configurado. Um resultado de risco baixo não comprova segurança.

## Configuração

As variáveis do processo têm prioridade sobre `backend/.env`. O arquivo é opcional e não deve ser versionado. Use uma linha `NOME=valor` por configuração, sem expansão de variáveis.

| Variável | Padrão | Uso |
| --- | --- | --- |
| FORBES_OLLAMA_URL | http://127.0.0.1:11434 | Endereço do Ollama |
| FORBES_OLLAMA_MODEL | qwen2.5:3b | Modelo instalado |
| FORBES_OLLAMA_TIMEOUT | 15.0 | Tempo limite HTTP em segundos |
| FORBES_AI_MAX_CONCURRENCY | 2 | Análises simultâneas por processo |
| FORBES_DB_PATH | forbes.db | Banco SQLite, relativo ao diretório de execução do backend |
| FORBES_MAX_PAYLOAD_BYTES | 10240 | Limite do corpo HTTP |
| FORBES_RATE_LIMIT_REQUESTS | 30 | Requisições por janela e IP |
| FORBES_RATE_LIMIT_WINDOW_SECONDS | 60 | Duração da janela |
| FORBES_CORS_ORIGINS | localhost e 127.0.0.1 na porta 5173 | Origens HTTP permitidas, separadas por vírgula |

A validação de conteúdo e a interface limitam a mensagem a 5.000 caracteres. A variável legada `FORBES_MAX_CONTENT_CHARS` do exemplo não altera esse limite. O limite de bytes pode rejeitar textos menores com caracteres multibyte.

## Portas e desenvolvimento

| Porta | Serviço |
| --- | --- |
| 8000 | Aplicação e API no modo padrão |
| 5173 | Vite no modo de desenvolvimento |
| 11434 | Ollama opcional |

Para editar com atualização automática, abra dois terminais. No primeiro

```powershell
cd backend
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

No segundo

```powershell
cd frontend
npm.cmd run dev
```

Abra http://localhost:5173. O Vite encaminha /api para a porta 8000 e avisa se 5173 estiver ocupada. Se usar outra porta no backend, defina `$env:FORBES_API_PORT = "8001"` antes de iniciar o Vite.

## Instalação manual

Caso prefira preparar as dependências explicitamente

```powershell
py -3 -m venv backend/.venv
.\backend\.venv\Scripts\python.exe -m pip install -r backend/requirements.txt
npm.cmd ci --prefix frontend
```

## Testes e verificação

```powershell
cd backend
.\.venv\Scripts\python.exe -m pytest -v
cd ../frontend
npm.cmd run build
```

Os testes usam respostas simuladas do Ollama. O esquema OpenAPI fica em /openapi.json e o status em /api/v1/health. A análise usa POST /api/v1/analyze com `content` e `channel` (whatsapp, sms, email, url ou message). O feedback usa POST /api/v1/feedback com `analysis_id`, `rating` e comentário opcional.

## Organização

- `backend/app/heuristic` contém regras de texto e URL.
- `backend/app/ai` contém o provedor Ollama e os prompts.
- `backend/app/services` coordena análise e persistência.
- `backend/app/db` contém o esquema e as consultas SQLite.
- `backend/app/security` contém controles de privacidade e frequência.
- `frontend/src` contém interface, estilos, tipos e cliente HTTP.
- `scripts/start.py` inicia a aplicação em uma porta.
- `docs/ARCHITECTURE.md` explica as camadas e `docs/HOSTING.md` descreve cuidados para publicação.

## Problemas comuns

- **Porta ocupada** Use `--port 8001` ou identifique o processo com `Get-NetTCPConnection -LocalPort 8000 -State Listen`.
- **IA indisponível** Confira `ollama list`, o nome do modelo e se /api/tags responde em 11434. O motor de regras continua ativo.
- **Falha de instalação** Confira `py --version`, `node --version` e `npm.cmd --version`. Instale as dependências manualmente pelos comandos acima.
- **Interface antiga** Encerre e inicie novamente para recompilar.
- **Erro de API** Confira /api/v1/health e a saída do terminal. No modo Vite, confira também a porta do proxy.

## Guia completo
Consulte o [Guia completo do Clarium](docs/GUIA_COMPLETO.md) ou baixe a [versão PDF](output/pdf/Clarium_Guia_Completo.pdf).
