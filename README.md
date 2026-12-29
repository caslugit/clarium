# Projeto Forbes — Plataforma de Prevenção de Crimes Digitais

Plataforma educativa e preventiva para ajudar pessoas sem conhecimento técnico a identificar sinais de phishing, engenharia social e fraudes digitais em mensagens (WhatsApp, SMS, e-mail) e links (URLs), operando com **orçamento R$ 0** e processamento local.

## Como executar localmente

### 1. Backend (FastAPI + SQLite)

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

### 2. Inteligência Artificial Local (Opcional — Ollama)

Se o [Ollama](https://ollama.com) estiver instalado localmente (`http://127.0.0.1:11434`):

```powershell
ollama pull qwen2.5:3b
```

> **Degradação graciosa:** Se o Ollama não estiver rodando, o motor heurístico continua funcionando normalmente e o relatório informa que a análise por IA está indisponível.

### 3. Frontend (React + TypeScript)

```powershell
cd frontend
npm.cmd install
npm.cmd run dev
```

Acesse `http://localhost:5173`.

### 4. Testes automatizados

```powershell
cd backend
$env:PYTHONPATH = "."
.\.venv\Scripts\python.exe -m pytest -v
```
