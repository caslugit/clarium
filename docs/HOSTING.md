# Fase 8 — Avaliação de Alternativas Gratuitas de Hospedagem (R$ 0)

Este documento avalia opções **realmente gratuitas** (sem depender de créditos temporários ou cartão obrigatório) para evoluir o Projeto Forbes do ambiente local para a nuvem, mantendo a separação entre **Frontend**, **Backend** e **IA (Ollama)**.

## 1. Frontend (Arquivos Estáticos React/Vite)

| Plataforma | Plano Gratuito | Pontos Fortes | Limitações |
| :--- | :--- | :--- | :--- |
| **Cloudflare Pages** | Ilimitado em largura de banda para sites estáticos | CDN global, HTTPS automático, sem cartão | Limite de builds mensais (suficiente para MVP) |
| **GitHub Pages** | Gratuito para repositórios públicos | Integração nativa com GitHub Actions | Sem proxy reverso nativo para `/api` |
| **Vercel / Netlify (Hobby)** | Gratuito para uso não comercial | Deploy contínuo simples | Restrições comerciais nos termos gratuitos |

**Recomendação:** **Cloudflare Pages** (ou GitHub Pages) para servir o build estático de `frontend/dist/`.

## 2. Backend (FastAPI + SQLite)

| Plataforma | Plano Gratuito | Pontos Fortes | Limitações |
| :--- | :--- | :--- | :--- |
| **Oracle Cloud Always Free (ARM/AMD)** | Permanente (sem expiração de créditos, mas exige verificação na criação) | VM completa, suporta SQLite persistente em disco e Docker | Processo de cadastro rigoroso |
| **Render (Free Web Service)** | Gratuito permanente | Deploy direto do GitHub | Hiberna após 15 min sem uso; disco efêmero (SQLite reseta no redeploy) |
| **Fly.io / Koyeb** | Níveis gratuitos limitados ou sujeitos a alterações | Boa latência | Podem exigir cartão para validação anti-abuso |

**Atenção ao SQLite:** Em serviços com disco efêmero (como Render Free), o arquivo `forbes.db` é perdido a cada reinício. Para manter SQLite gratuito e persistente, prefira uma VM Always Free (ex.: Oracle Cloud) ou execute o backend localmente/em servidor próprio com volume persistente.

## 3. Motor de IA (Ollama)

Modelos locais (como `qwen2.5:3b` ou `llama3.2:3b`) exigem **2 GB a 6 GB de RAM** e CPU razoável (ou GPU). Serviços gratuitos de PaaS (Render Free, Koyeb Free) possuem apenas ~512 MB de RAM e **não comportam o Ollama**.

### Estratégia recomendada (Arquitetura Desacoplada)

1. **Cenário MVP (R$ 0 real):** Backend e Ollama rodam juntos no computador do desenvolvedor ou em uma VM *Always Free* com RAM suficiente (ex.: instância ARM Ampere *Always Free* da Oracle Cloud).
2. **Cenário Híbrido Seguro:** Backend hospedado gratuitamente na nuvem se comunicando com o Ollama rodando em máquina própria via túnel privado autenticado (ex.: **Cloudflare Tunnel** ou **Tailscale**), **nunca** expondo a porta `11434` do Ollama diretamente para a internet pública.
3. **Fallback Garantido:** Mesmo que o nó de IA fique offline, o backend continua entregando 100% da análise heurística sem indisponibilidade do serviço.
