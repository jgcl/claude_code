---
title: Atualizações dos containers Docker do MiniPC
aliases: [versões Docker do MiniPC, containers desatualizados, auditoria de imagens Docker]
tags: [rede-domestica, minipc, docker, atualizacoes]
status: active
created: 2026-12-22
updated: 2026-12-22
---
# Atualizações dos containers Docker do MiniPC

## Auditoria de 22/12/2026

Consulta ao MiniPC (`ssh dev`, host `gabriel-ALLOY9-7940HS`) às 00h01 BRT. Foram encontrados 32 containers, 31 em execução e um parado (`adguard-goin-dns-1`), com 24 imagens distintas. Das 22 imagens públicas distintas, 14 tinham atualização disponível, abrangendo 22 containers (21 ativos). Oito imagens públicas estavam atualizadas. Caddy e Bufunfa usam builds locais.

A consulta usou `docker ps -a`, `docker inspect` e `docker image inspect` para conferir as imagens efetivamente usadas, inclusive as referenciadas apenas por digest. Foram consultados os manifests dos registries Docker Hub, GHCR, LSCR e Quay, a configuração linux/amd64, labels de versão e releases dos projetos. Para imagens com tags fixas, o critério é a versão estável mais recente do canal em uso. Sonarr está no canal `develop` (5 beta); Python e PostgreSQL também têm as versões mais recentes de suas linhas atuais conferidas. Um digest mais recente com a mesma versão indica um novo build.

| Serviço / imagem | Containers | Versão em uso | Atualização | Versão disponível | Fonte |
| --- | ---: | --- | --- | --- | --- |
| AdGuard Home | 1 | 1.0.1 | Sim | 1.0.3 | [Tags](https://hub.docker.com/r/adguard/adguardhome/tags) |
| Autobrr | 1 | 1.94.0 | Atualizado | 1.94.0 | [Releases](https://github.com/autobrr/autobrr/releases) |
| Bazarr | 1 | 1.6.3-ls377 | Atualizado | 1.6.3-ls377 | [Tags](https://hub.docker.com/r/linuxserver/bazarr/tags) |
| Blackbox Exporter | 1 | 0.29.1 | Sim | 0.30.0 | [Tags](https://hub.docker.com/r/prom/blackbox-exporter/tags) |
| Bufunfa API | 1 | Build local, Alpine 3.24.4 | Base atual; revisão da API indeterminada | Alpine 3.24.4; main `b533707` | [Alpine](https://hub.docker.com/_/alpine) |
| cAdvisor | 1 | 0.61.1 | Atualizado | 0.61.1 | [Releases](https://github.com/google/cadvisor/releases) |
| Caddy | 1 | 2.11.9 + plugin Cloudflare 0.2.4 | Versões atuais; builder atualizado no registry | 2.11.9 + 0.2.4; novo digest do builder | [Caddy](https://hub.docker.com/_/caddy), [plugin](https://github.com/caddy-dns/cloudflare/tags) |
| Cloudflared | 7 | 2026.12.0 | Sim | 2026.12.2 | [Tags](https://hub.docker.com/r/cloudflare/cloudflared/tags) |
| Grafana | 1 | 13.3.2 | Sim | 13.4.0 (13.3.3 na linha 13.3) | [Tags](https://hub.docker.com/r/grafana/grafana/tags) |
| Jellyfin | 1 | 12.4 | Atualizado | 12.4 | [Tags](https://hub.docker.com/r/jellyfin/jellyfin/tags) |
| Nginx Alpine | 3 | 1.31.10 | Sim | 1.31.11 | [Tags](https://hub.docker.com/_/nginx/tags) |
| Node Exporter | 1 | 1.13.1 | Atualizado | 1.13.1 | [Quay](https://quay.io/repository/prometheus/node-exporter?tab=tags) |
| PostgreSQL Alpine | 1 | 18.7 | Novo build | 18.7 (também existe 19.0) | [Tags](https://hub.docker.com/_/postgres/tags) |
| Prometheus | 1 | 3.16.0 | Sim | 3.17.0 | [Tags](https://hub.docker.com/r/prom/prometheus/tags) |
| Prometheus Alertmanager | 1 | 0.35.1 | Atualizado | 0.35.1 | [Tags](https://hub.docker.com/r/prom/alertmanager/tags) |
| Prowlarr | 1 | 3.1.0.5799-ls171 | Novo build | 3.1.0.5799-ls173 | [Tags](https://hub.docker.com/r/linuxserver/prowlarr/tags) |
| Python Slim (minipc-status) | 1 | 3.13.18 | Novo build | 3.13.18 (também existe 3.15.3) | [Tags](https://hub.docker.com/_/python/tags) |
| qBittorrent | 1 | 5.3.1_v2.1.3-ls492 | Novo build | 5.3.1_v2.1.3-ls495 | [Tags](https://hub.docker.com/r/linuxserver/qbittorrent/tags) |
| Radarr | 1 | 7.0.3.10918-ls330 | Novo build | 7.0.3.10918-ls331 | [Tags](https://hub.docker.com/r/linuxserver/radarr/tags) |
| Redis | 1 | 8.12.0 | Sim | 8.12.2 | [Tags](https://hub.docker.com/_/redis/tags) |
| Seerr | 1 | 3.5.2 | Atualizado | 3.5.2 | [Releases](https://github.com/seerr-team/seerr/releases) |
| Smokeping Prober | 1 | 0.12.0 | Atualizado | 0.12.0 | [Quay](https://quay.io/repository/superq/smokeping-prober?tab=tags) |
| Sonarr (develop) | 1 | 5.0.0.3119-ls216 | Sim | 5.0.0.3190-ls218 | [Tags](https://hub.docker.com/r/linuxserver/sonarr/tags) |
| Speedtest Exporter | 1 | latest (`f805ed4`) | Nova revisão | latest (`faf016a`) | [GHCR](https://github.com/cheddarBiscuit/speedtest-exporter/pkgs/container/speedtest-exporter) |

### Detalhes

- Cloudflared está em sete containers: `minipc-ssh-cloudflared`, `media-cloudflared`, `rede-domestica-minipc-tunnel-1`, `rede-domestica-cloudflared-1`, `bufunfa-frontend-cloudflared-1`, `home-network-monitoring-cloudflared-1` e `adguard-cloudflared-1`. Nginx está em `adguard-goin-dns-1` (parado), `adguard-tunnel-proxy-1` e `bufunfa-frontend-web-1`.
- Python 3.13.18: digest atual `168d3a5d10f2`, novo `608ead88b4be` para `3.13-slim`. PostgreSQL 18.7: digest atual `0115267ab5a5`, novo `8b91ad9fee48` para `18-alpine`. A troca para PostgreSQL 19 exige migração de versão principal.
- Caddy: o Dockerfile fixa a imagem `2.11.9-builder-alpine` no digest `86e132d1d6db`; o registry publica `9b3b78b3c321` com a mesma tag. O digest da base de runtime `2.11.9-alpine` permanece `003a97808e78`. A versão do Caddy e do plugin DNS Cloudflare foram conferidas dentro do container.
- Bufunfa: a base Alpine 3.24 fixada no Dockerfile tem o mesmo digest do registry (`f59abe656b69`). O binário da API é montado de `/Projects/bufunfa/backend/.tmp/api`; o Go embutiu a revisão `4655880` e `vcs.modified=true`. O checkout e a branch remota estavam em `b533707` (21/12/2026). O hash do binário executado bate com o arquivo montado. O estado modificado durante a compilação impede comprovar a correspondência exata com o commit atual.
- Speedtest Exporter não tem release semântica publicada. A imagem atual foi criada em 02/12 e a nova em 15/12, verificadas pelo digest e pela revisão do repositório.
- A auditoria é informativa. Nenhuma imagem foi baixada, nenhuma configuração Compose foi alterada e nenhum container foi recriado.

## Links
- Pai: [[MOC-Areas]]
- Relacionadas: [[midia-minipc]], [[backup-minipc]], [[painel-minipc]], [[financeiro2]]
