# Guia completo do Clarium

O Clarium é uma plataforma educativa para identificar sinais de golpes em mensagens e links. Este guia explica o funcionamento, a instalação no Windows, a configuração da IA local e a manutenção. A análise é passiva e seus resultados servem como apoio à decisão.

## 1 Visão geral

O usuário escolhe o canal, cola uma mensagem ou URL e recebe um relatório com nível de risco, pontuação, indícios e orientações. O sistema evita visitar os links enviados. A ausência de indícios não comprova que uma mensagem seja segura.

O repositório ainda usa o nome Forbes em variáveis de ambiente e no nome padrão do banco. Esses identificadores foram mantidos para preservar configurações e dados existentes.

## 2 Tecnologias e organização

- Frontend usa React, TypeScript e Vite. Os estilos estão em frontend/src/styles.css.
- Backend usa FastAPI e Python. A entrada da aplicação fica em backend/app/main.py.
- O motor heurístico fica em backend/app/heuristic e contém as regras de texto e URL.
- A integração opcional com Ollama fica em backend/app/ai.
- O SQLite e as consultas ficam em backend/app/db.
- O serviço de análise fica em backend/app/services.
- Os testes estão em backend/tests e o iniciador em scripts/start.py.

## 3 Instalação no Windows

Instale Python 3.10 ou superior, Node.js com npm e, se desejar usar IA, Ollama. O comando py deve estar disponível para criar um ambiente virtual novo.

Na pasta do projeto, execute o iniciador abaixo.

~~~powershell
.\start.bat
~~~

Na primeira execução, o script cria backend/.venv e instala as dependências quando esse ambiente não existe. Se frontend/node_modules não existir, instala os pacotes com npm ci. O iniciador compila a interface e abre o navegador quando a API estiver pronta.

A aplicação usa http://127.0.0.1:8000. Encerre com Ctrl+C. Se a porta estiver ocupada, escolha outra.

~~~powershell
.\start.bat --port 8001
~~~

A opção --no-browser evita abrir o navegador. A compilação é refeita a cada início. O iniciador não encerra processos que já estejam usando uma porta.

## 4 Instalação manual

Para preparar as dependências explicitamente, execute na raiz do projeto.

~~~powershell
py -3 -m venv backend/.venv
.\backend\.venv\Scripts\python.exe -m pip install -r backend/requirements.txt
npm.cmd ci --prefix frontend
~~~

Se um ambiente virtual existente estiver incompleto, execute novamente a instalação com pip. Se os pacotes do frontend estiverem inconsistentes, execute npm ci na pasta frontend.

## 5 Portas e desenvolvimento

No modo padrão, o FastAPI serve os arquivos compilados e a API na mesma origem, usando a porta 8000. O Ollama usa normalmente a porta 11434. Durante desenvolvimento, o Vite usa a porta 5173 e encaminha /api para o backend.

Para atualização automática, inicie o backend em um terminal.

~~~powershell
cd backend
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
~~~

Em outro terminal, na raiz do projeto, inicie o Vite.

~~~powershell
cd frontend
npm.cmd run dev
~~~

Abra http://localhost:5173. Se o backend usar outra porta, defina $env:FORBES_API_PORT = "8001" no terminal do Vite antes de iniciá-lo. O Vite avisa quando sua porta está ocupada.

## 6 Configuração da IA

Ollama executa modelos locais como Qwen e Llama. Não é necessária chave de API para o serviço local. A IA gera explicações complementares e não determina a pontuação de risco.

Com o Ollama em execução, instale o modelo desejado.

~~~powershell
ollama pull qwen2.5:3b
ollama list
~~~

Para usar Llama, instale um modelo como llama3.2:3b e altere o nome no arquivo de configuração. Copie backend/.env.example para backend/.env e ajuste FORBES_OLLAMA_MODEL. Reinicie o Clarium após editar o arquivo.

O endereço padrão é http://127.0.0.1:11434. Se o serviço estiver indisponível, o modelo não estiver instalado ou a resposta exceder o tempo limite, a análise heurística continua disponível. A primeira geração pode levar mais tempo para carregar o modelo.

O projeto não inclui integração com APIs comerciais de modelos. Um endereço remoto configurado recebe o conteúdo enviado para análise. Avalie privacidade e segurança antes de usar esse modo.

## 7 Configurações do backend

As variáveis do processo têm prioridade sobre backend/.env. Use uma configuração por linha no formato NOME=valor. O arquivo .env real deve permanecer fora do Git.

- FORBES_OLLAMA_URL define o endereço do serviço Ollama.
- FORBES_OLLAMA_MODEL define o nome do modelo, com padrão qwen2.5:3b.
- FORBES_OLLAMA_TIMEOUT define o tempo limite HTTP em segundos, com padrão 15.
- FORBES_AI_MAX_CONCURRENCY limita análises simultâneas por processo, com padrão 2.
- FORBES_DB_PATH define o caminho do SQLite, com padrão forbes.db.
- FORBES_MAX_PAYLOAD_BYTES limita o corpo HTTP, com padrão 10240 bytes.
- FORBES_RATE_LIMIT_REQUESTS e FORBES_RATE_LIMIT_WINDOW_SECONDS definem a frequência permitida, com padrões 30 requisições por 60 segundos.
- FORBES_CORS_ORIGINS define as origens autorizadas, separadas por vírgulas.

O conteúdo é limitado a 5000 caracteres pelo esquema da API e pela interface. O limite de bytes pode rejeitar textos menores com caracteres multibyte.

## 8 Fluxo de análise

O navegador envia conteúdo e canal à API. O backend valida o pedido e executa as regras locais. O motor examina padrões de engenharia social e características de URLs, remove indícios duplicados e soma os pesos até o máximo de 100 pontos.

As faixas são baixo abaixo de 20 pontos, moderado de 20 a 44, alto de 45 a 69 e crítico a partir de 70. A pontuação representa indícios encontrados, sem estimar uma probabilidade estatística de fraude.

Quando há uma IA disponível, o serviço solicita uma explicação estruturada. O resultado inclui recomendações e limitações. O sistema registra metadados no SQLite e retorna o relatório ao navegador.

## 9 API e exemplos

O status está em GET /api/v1/health. A descrição do contrato está em GET /openapi.json. O status da IA verifica a disponibilidade do serviço e do modelo configurado.

O endpoint POST /api/v1/analyze recebe content e channel. Os canais aceitos são whatsapp, sms, email, url e message. Exemplo de corpo JSON.

~~~json
{"content":"Aviso de conta suspensa. Confirme seus dados.","channel":"sms"}
~~~

A resposta inclui analysis_id, risk_level, score, evidences, extracted_urls, limitations, recommendations e ai_analysis. Os links são exibidos como texto na interface.

O endpoint POST /api/v1/feedback recebe analysis_id, rating e comment opcional com até 300 caracteres. Os valores de rating são helpful, false_positive e missed_threat. O identificador precisa existir no banco. O registro bem-sucedido retorna HTTP 201.

Erros comuns incluem HTTP 413 para corpo grande, 422 para dados inválidos, 429 para excesso de requisições e 404 para feedback sem análise correspondente.

## 10 Banco e privacidade

O SQLite cria tabelas na inicialização. O registro da análise inclui identificador, hash SHA-256 do conteúdo, canal, nível, pontuação, versão das regras, códigos dos indícios, disponibilidade da IA e data. O texto original não é gravado nessa tabela.

O hash permite correlação e pode ser vulnerável a tentativas de adivinhação. O comentário de feedback é armazenado como texto e pode conter dados pessoais. Evite inserir informações sensíveis e proteja o arquivo do banco.

As tabelas rule_versions e known_indicators guardam versões e indicadores previstos no esquema. O feedback fica registrado para revisão humana. Não há aprendizado automático das regras a partir dele.

## 11 Segurança e limites

O motor não visita os links fornecidos. O backend usa consultas parametrizadas, validação de entradas, limites de tamanho e frequência e cabeçalhos de segurança. A interface renderiza texto com os mecanismos padrão do React.

O limitador é mantido em memória por processo. A IA recebe conteúdo não confiável e sua resposta é validada. Essas medidas reduzem riscos e não garantem proteção completa contra instruções maliciosas.

O projeto não consulta reputação externa nem verifica páginas reais. Falsos positivos e negativos são possíveis. Confirme mensagens suspeitas pelos canais oficiais da instituição.

## 12 Testes e manutenção

Execute a suíte do backend e compile o frontend.

~~~powershell
cd backend
.\.venv\Scripts\python.exe -m pytest -v
cd ../frontend
npm.cmd run build
~~~

Os testes simulam o Ollama para evitar dependência de um modelo instalado. Ao alterar regras, atualize os testes e avalie se a versão em rules_data.py deve mudar. Ao alterar respostas da API, revise os tipos em frontend/src/types/analysis.ts.

## 13 Solução de problemas

Se a porta estiver ocupada, use outra com --port ou consulte os processos em escuta com o comando abaixo.

~~~powershell
Get-NetTCPConnection -LocalPort 8000 -State Listen
~~~

Para verificar o Ollama, execute ollama list e consulte http://127.0.0.1:11434/api/tags. Confira se o nome do modelo corresponde à configuração. Aumente o timeout se o modelo demorar para carregar.

Se a interface estiver desatualizada, reinicie o iniciador para recompilar. Em desenvolvimento, confira o proxy do Vite e a porta do backend. Para verificar a API, abra /api/v1/health na origem da aplicação.

Se a instalação falhar, confira py --version, node --version e npm.cmd --version. Reinstale as dependências pelos comandos da instalação manual.

## 14 Publicação

O iniciador foi preparado para uso local. Uma publicação pública exige HTTPS, configuração de proxy, controle de acesso adequado, monitoramento e revisão de privacidade. Mantenha o Ollama em rede privada.

O SQLite precisa de armazenamento persistente e backups. Defina retenção e exclusão dos dados. Para múltiplas instâncias, avalie um banco e um limitador de requisições compartilhados. Consulte docs/HOSTING.md para os cuidados de operação.
