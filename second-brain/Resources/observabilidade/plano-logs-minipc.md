---
title: Plano de logs centralizados no minipc
aliases: [logs do minipc, Loki no Grafana, retenção de logs]
tags: [observabilidade, docker, grafana, loki, alloy]
status: planned
created: 2026-12-05
updated: 2026-12-05
---
# Plano de logs centralizados no minipc

Guardar 30 dias de logs operacionais e pesquisá-los no Grafana para investigar incidentes de DNS, túnel ou API. Hoje o Docker limita cada contêiner a três arquivos de até 10 MB. Essa rotação atende a consultas rápidas. O Prometheus já coleta métricas e envia alertas ao Alertmanager.

## Piloto

1. Começar pelos logs da API e do Nginx do Bufunfa, dos contêineres `cloudflared` e pelos erros do AdGuard. O histórico de consultas DNS do AdGuard fica fora do piloto. Filtrar credenciais, cookies e outros dados sensíveis antes do envio.
2. Adicionar Grafana Alloy e Loki em modo monolítico ao `docker-compose.yml` de `/Projects/grafana`. O Alloy lê a saída dos contêineres pela API Docker. Restringir o acesso do coletor às operações necessárias de descoberta e leitura de logs. Manter Alloy e Loki na rede interna do Compose. [Coleta Docker com Alloy](https://grafana.com/docs/alloy/latest/reference/components/loki/loki.source.docker/)
3. Montar diretórios persistentes `loki_data/` e `alloy_data/` dentro do projeto para os logs, o índice e as posições de leitura. Ignorar ambos no Git e no build Docker. Fixar os digests das imagens, documentar os parâmetros em `.env.example` e manter a rotação local dos contêineres.
4. Usar TSDB com índice diário e retenção de `720h` no Compactor. Configurar o armazenamento de pedidos de remoção conforme a versão do Loki. Provisionar o Loki como fonte de dados do Grafana e usar rótulos estáveis de projeto e serviço. Manter IDs de requisição no conteúdo pesquisável. [Retenção do Loki](https://grafana.com/docs/loki/latest/operations/storage/retention/)
5. Medir o espaço livre antes do piloto e a taxa de crescimento por sete dias. Usar essa taxa para estimar o espaço de 30 dias com margem e configurar alerta de disco no Prometheus. Só ampliar as fontes após conferir o consumo. [Armazenamento local do Loki](https://grafana.com/docs/loki/latest/operations/storage/filesystem/)

## Validação e retorno

- Validar o Compose e as configurações do Alloy e do Loki no minipc. Confirmar que um evento conhecido de cada fonte aparece no Grafana Explore e que os filtros por serviço funcionam.
- Reiniciar Alloy e Loki. Conferir que a coleta retoma, os registros anteriores seguem consultáveis e o Grafana continua acessível pela rede local.
- Testar a expiração em ambiente isolado com o menor prazo de retenção aceito pela versão escolhida. Conferir a remoção dos registros antigos e a consulta dos recentes. Revisar espaço em disco após o piloto.
- Para interromper o piloto, parar o Alloy e retirar a fonte de dados e os serviços adicionados do Compose. Preservar os diretórios de dados para inspeção. Após validar, fazer commit só dos arquivos da tarefa e enviar à branch `main` remota.

## Links

- Pai: [[MOC-Resources]]
- Relacionadas: [[financeiro2]], [[roteadores]], [[tunel-cloudflare]]
