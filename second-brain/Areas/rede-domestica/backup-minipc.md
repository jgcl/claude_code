---
title: Backup dos serviços do MiniPC no GitHub
aliases: [backup do MiniPC, bkp configurações MiniPC, restaurar serviços MiniPC]
tags: [rede-domestica, minipc, backup, github, age, restauracao]
status: active
created: 2026-12-21
updated: 2026-12-21
---
# Backup dos serviços do MiniPC no GitHub

**Preferência de Gabriel (2026-12-21):** fazer backup das configurações de todos os serviços do MiniPC no GitHub sob demanda, algumas vezes por mês quando ele pedir ao Codex. O Bufunfa é a exceção e exige backup completo dos dados financeiros além da configuração. Os dados dos demais serviços são descartáveis, inclusive os históricos de métricas e Speedtest, o histórico DNS, os torrents e os arquivos de mídia. O procedimento usa o esquema estabelecido neste documento para facilitar uma reinstalação.

O repositório privado [jgcl/minipc-backup](https://github.com/jgcl/minipc-backup) guarda o script e as [releases](https://github.com/jgcl/minipc-backup/releases) com snapshots criptografados. Os repositórios originais continuam versionando os arquivos Compose e o código.

## Executar um novo backup

1. Conferir o inventário atual com Docker, serviços e timers do systemd e comparar os volumes e configurações persistentes com o script. Incluir configurações de serviços novos antes de rodar o backup. Preservar as exclusões de dados descartáveis.
2. No MiniPC:

~~~bash
cd /Projects/minipc-backup
git pull --ff-only
./backup.sh
~~~

3. Aguardar captura, validação da descriptografia, checagem das exclusões, upload e conferência dos SHA-256 retornados pelo GitHub. Confirmar que a release está publicada no repositório privado, os serviços voltaram a executar e o espaço temporário foi liberado.
4. Atualizar esta nota com a data, o link, o tamanho e eventuais limitações do último backup. Manter as releases anteriores.

O script pausa temporariamente os contêineres que gravam configurações ou bancos durante a cópia e retoma os serviços antes do envio. O backup é manual e não tem agendamento.

## Cobertura

- Mídia: Sonarr, Radarr, Prowlarr, Bazarr, Jellyfin, Seerr, qBittorrent e Autobrr. Configurações, contas, perfis, filtros, integrações e bancos que armazenam configurações. Exclui biblioteca, downloads, arquivos de torrent e retomada do qBittorrent, logs e metadados regeneráveis.
- Monitoramento: Grafana, Prometheus, Alertmanager, Redis e exportadores. Dashboards, fontes de dados, regras de alerta, Compose, configurações e inventário dos plugins. Exclui amostras do Prometheus, incluindo Speedtest, históricos e caches do monitoramento.
- AdGuard: YAML, regras DNS e filtros. Exclui histórico de consultas, estatísticas e sessões.
- Bufunfa: fonte, Compose, configurações, bancos PostgreSQL e dump SQL completo, incluindo dados financeiros.
- Rede e host: Caddy, painel, conectores Cloudflare, hotspot, SSH, mDNS, RustDesk, WARP, certificados, credenciais, cron, unidades systemd, scripts, configuração do Linux, inventário de pacotes, discos, redes Docker e volumes. A exportação Cloudflare inclui DNS, túneis, ingressos, rotas e políticas Access disponíveis pelo token.

Bancos de aplicações que misturam configurações e estado precisam ser preservados para permitir restauração compatível. Os históricos que têm armazenamento próprio são excluídos. Os arquivos publicados são criptografados com age e têm manifesto SHA-256. Os valores das chaves e dos segredos ficam fora do Git em texto claro.

## Último backup validado

Em 2026-12-21 às 17h02 (BRT), a release [backup-20261221T200118Z](https://github.com/jgcl/minipc-backup/releases/tag/backup-20261221T200118Z) foi publicada com 9 arquivos, total de 87.339.007 bytes (87,3 MB). Foram conferidos os hashes de todos os arquivos recebidos pelo GitHub, a descriptografia dos arquivos e as exclusões de mídia e históricos. Nove bancos SQLite passaram no PRAGMA quick_check. O dump PostgreSQL do Bufunfa foi restaurado em contêiner isolado e retornou 30 tabelas públicas. Os 31 contêineres originalmente ativos voltaram a executar. O rascunho anterior com histórico de métricas foi removido após Gabriel esclarecer a cobertura.

A exportação Cloudflare recuperou 51 registros DNS, sete túneis e 11 aplicações Access. O token recebeu HTTP 403 ao consultar grupos Access e perfis WARP padrão e personalizados. As configurações locais do WARP foram incluídas. Essas políticas remotas permanecem na conta Cloudflare. A reinstalação completa e a descriptografia com a chave do Mac ainda não foram realizadas.

## Recuperação

Siga o [README de recuperação](https://github.com/jgcl/minipc-backup/blob/main/README.md). O backup usa dois destinatários age: a identidade local em ~/.config/minipc-backup/identity.txt e a chave SSH ED25519 correspondente ao Mac. A chave pública em ~/.ssh/authorized_keys foi comparada com a chave pública da conta jgcl no GitHub; fingerprint SHA256:IuanYkTgYFLphq7MWWbcC6lCwxB1ZuYgfoKT9bZA0vA.

Preserve a chave privada SSH correspondente no Mac para recuperar o último snapshot mesmo após perda completa do SSD. Use a identidade local para verificar novos backups enquanto o MiniPC estiver funcionando. As chaves privadas nunca são registradas nesta nota nem no GitHub.

## Links
- Pai: [[MOC-Areas]]
- Relacionadas: [[armazenamento-minipc]], [[midia-minipc]], [[painel-minipc]], [[hotspot-minipc]], [[acesso-remoto-cloudflare]], [[financeiro2]]
