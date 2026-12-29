# Publicação

O modo padrão foi preparado para uso local. Uma publicação pública exige configuração adicional e revisão de segurança.

## Preparação

Compile o frontend com `npm.cmd run build` em frontend. Execute o backend com um servidor ASGI e configure o proxy reverso HTTPS para encaminhar a interface e /api na mesma origem. Configure a origem CORS quando houver origens distintas. Não exponha o Ollama diretamente à internet.

## Persistência e operação

O SQLite precisa de volume persistente e backups. Defina permissões, retenção e exclusão de dados antes de receber usuários. O limitador em memória não é compartilhado entre processos e perde estado ao reiniciar. Para múltiplas instâncias, implemente limites compartilhados e avalie um banco adequado à concorrência.

## IA

Mantenha o modelo em rede privada, com capacidade de memória suficiente. Um provedor remoto recebe o texto analisado. Avalie autorização, transporte seguro, privacidade e custos antes de habilitá-lo. Sem IA, a análise heurística continua disponível.

## Verificações

Teste HTTPS, limites de requisição, restauração do banco, acesso aos logs e funcionamento sem Ollama. A configuração de desenvolvimento e o servidor local não constituem uma implantação pública pronta.
