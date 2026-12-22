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

## Risco de perda de configurações em atualizações (22/12/2026)

Foram verificados de forma somente leitura os 32 containers, os mounts ativos, a camada gravável (`docker diff`) e a configuração efetiva de cada projeto (`docker compose --profile '*' config --format json`). Com os arquivos Compose atuais, todos os mounts ativos correspondem à configuração declarada. Os arquivos de configuração e bancos dos serviços com estado foram conferidos por existência, sem ler seus conteúdos. Em uma recriação normal com os mesmos mounts, o Compose preserva o armazenamento montado. [Documentação do Docker](https://docs.docker.com/reference/cli/docker/compose/up/)

**Risco concreto encontrado no Bufunfa.** Os dois containers dependem de credenciais atualmente presentes no ambiente do container, mas ausentes quando o Compose é resolvido diretamente na sessão SSH:

- `bufunfa-backend-api-1`: `GOOGLE_CLIENT_ID`, `GOOGLE_CLIENT_SECRET` e `JWT_SECRET` aparecem vazias no Compose e no `/Projects/bufunfa/backend/.env`. O container ativo tem todas preenchidas e `AUTH_REQUIRED=true`. O comando `kcenv list .env` no backend informou `vazio e fora do chaveiro` para as três nessa sessão SSH. Uma recriação sem recuperar esses valores pode impedir login e invalidar sessões. O banco financeiro permanece em mount separado.
- `bufunfa-frontend-cloudflared-1`: `TUNNEL_TOKEN` está presente no ambiente ativo e vazio no Compose resolvido. O frontend não tem arquivo `.env` no MiniPC nem mount de token. Seu README orienta carregar o token do chaveiro antes de executar o Compose com o perfil `tunnel`. Uma recriação sem o token pode derrubar o acesso público. A disponibilidade das credenciais no Keychain do Mac ou em outra sessão do GNOME Keyring não foi verificada.
- O backup validado de 21/12/2026, às 17h02 BRT, foi feito depois da criação desses dois containers. O script `/Projects/minipc-backup/backup.sh` inclui o `docker inspect` completo no inventário criptografado (`inventory.tar`), oferecendo uma possível origem de recuperação das variáveis. Seus valores não foram conferidos nesse arquivo durante esta auditoria. O procedimento de atualização deve verificar a disponibilidade das mesmas credenciais antes de recriar os dois containers.

| Serviço | Qtd. | Risco na atualização | Persistência e evidência |
| --- | ---: | --- | --- |
| Bufunfa API | 1 | Alto se recriar sem credenciais | Binário bind-mounted em `/opt/financeiro`; variáveis de SSO/JWT ausentes no Compose resolvido. |
| Cloudflared do Bufunfa | 1 | Alto se recriar sem token | Token somente no ambiente ativo; recuperação precisa ser verificada. |
| PostgreSQL do Bufunfa | 1 | Baixo no rebuild 18.7; alto em 18→19 | `/Projects/bufunfa/backend/.postgres_data` montado em `/var/lib/postgresql`; `PG_VERSION` confirmado como 18 em `/var/lib/postgresql/18/docker`. Versão 19 requer migração com dump/restore ou pg_upgrade. [Documentação PostgreSQL](https://www.postgresql.org/docs/18/upgrading.html) |
| Grafana | 1 | Moderado | `/var/lib/grafana` persistido, incluindo `grafana.db` (1,9 MB) e plugins. Dashboards provisionados vêm do host. A versão 13.4 executa migração da tabela de anotações e pode afetar plugins ou rollback. [Guia 13.4](https://grafana.com/docs/grafana/latest/upgrade-guide/upgrade-v13/upgrade-v13.4/) |
| Sonarr | 1 | Moderado | `/config` persistido em `/Projects/media/sonarr/config`, incluindo `config.xml` e `sonarr.db`. Está em Sonarr 5 beta (develop); manter esse canal na atualização para 5.0.0.3190. A tag latest é Sonarr 4 e poderia causar downgrade incompatível. [Tags LinuxServer](https://hub.docker.com/r/linuxserver/sonarr/tags), [backup Sonarr](https://wiki.servarr.com/sonarr/faq) |
| qBittorrent, Prowlarr, Radarr | 3 | Baixo nos rebuilds identificados | Cada `/config` é bind-mounted, com qBittorrent.conf e BT_backup ou config.xml e banco SQLite confirmados. Downloads e mídia também são mounts do host. |
| AdGuard Home | 1 | Baixo na versão 1.0.3 | Bind mounts para `conf` e `work`; AdGuardHome.yaml e diretório de dados existem. As mudanças de 1.0.1 a 1.0.3 não indicam migração destrutiva de configuração. [Comparação das versões](https://github.com/AdguardTeam/AdGuardHome/compare/v1.0.1...v1.0.3) |
| Autobrr, Bazarr, Jellyfin, Seerr | 4 | Baixo quanto à recriação | Configurações e bancos presentes em mounts específicos; são imagens já atualizadas na auditoria de versões. |
| Outros Cloudflared | 6 | Baixo | Cada token é um arquivo/secret montado somente para leitura. Ingressos dos túneis permanecem na Cloudflare. |
| Nginx | 3 | Baixo | Arquivos de configuração são bind mounts somente para leitura; frontend Bufunfa também monta o dist do host. Um container (goin-dns) já estava parado. |
| Caddy | 1 | Baixo com o mesmo volume | Certificados em `rede-domestica_caddy_data:/data`. `/config/caddy/autosave.json` fica na camada do container, mas seu JSON é idêntico ao Caddyfile adaptado. Caddy inicia com `--config`, sem `--resume`, e admin API desabilitada. O Caddyfile da imagem coincide com o do repositório. |
| Python (minipc-status) | 1 | Baixo na mesma linha 3.13 | check.py montado do host e estado no volume nomeado `rede-domestica_minipc_status`. |
| Prometheus | 1 | Baixo quanto à configuração | `/etc/prometheus` montado do host; TSDB em mount de `/prometheus`. |
| Redis | 1 | Baixo na versão 8.12.2 | `/data` persistido no host, com dump.rdb confirmado. |
| Speedtest Exporter | 1 | Baixo quanto à configuração | `/home/speedtest/.config` e script de rotação montados; nova revisão troca Java 17 por 25 e conserva as variáveis de configuração. [Comparação das revisões](https://github.com/cheddarBiscuit/speedtest-exporter/compare/f805ed4...faf016a) |
| Blackbox Exporter, Node Exporter, cAdvisor, Smokeping Prober e Alertmanager | 5 | Baixo | Arquivos de configuração, scripts ou dados pertinentes são montados do host; Alertmanager possui também mount persistente para o estado. |

O mesmo volume nomeado do painel é compartilhado pelo Caddy e pelo minipc-status. Remover volumes nomeados do projeto rede-domestica com `docker compose down -v` eliminaria os certificados do Caddy e o estado do painel. Uma recriação normal preserva esses volumes. [Documentação Docker Compose down](https://docs.docker.com/reference/cli/docker/compose/down/)

Os dois túneis `rede-domestica-cloudflared-1` e `rede-domestica-minipc-tunnel-1` ainda registram no Docker o arquivo antigo `compose.yaml`, que não existe mais. A configuração vigente está em `/Projects/claude_code/deploy/rede-domestica/docker-compose.yml` e reproduz seus mounts. Os perfis `local-https`, `minipc-public` e `tunnel` aparecem em projetos pertinentes. A atualização futura precisa usar o arquivo e os perfis corretos.

A proteção disponível é o backup validado de 21/12/2026, documentado em [[backup-minipc]], que inclui os bancos de configuração e o dump financeiro restaurado em um container isolado. Alterações posteriores ao snapshot não foram verificadas nele. Esta auditoria não criou backup, não baixou imagens, não alterou arquivos do MiniPC e não recriou ou parou containers. Os riscos são baseados na persistência e nas notas das versões; a compatibilidade integral das novas imagens não foi testada em execução.

## Simulação de novo deploy do Bufunfa e do túnel (22/12/2026)

A investigação posterior confirmou a recuperação das credenciais e testou a preparação do deploy sem alterar os containers de produção.

### Credenciais e Makefile

- O Secret Service do MiniPC tem os três itens `GOOGLE_CLIENT_ID`, `GOOGLE_CLIENT_SECRET` e `JWT_SECRET` no serviço `kcenv:/Projects/bunfufa/backend` (grafia antiga incorreta). Esse diretório deixou de existir; o checkout atual é `/Projects/bufunfa/backend`. Todos os valores foram recuperados por `secret-tool lookup` e comparados em memória, individualmente, com o ambiente ativo da API. Os três coincidem. Nenhum valor foi exibido ou gravado em arquivo.
- O `kcenv run .env` normal no caminho atual não encontra essas entradas, pois o serviço do kcenv depende do diretório absoluto. Antes de um deploy, carregar os valores do serviço antigo no ambiente, ou corrigir o cadastro no chaveiro mediante uma mudança autorizada.
- O Makefile inclui `.env` com `-include .env` e exporta as variáveis. Uma execução de teste do próprio Makefile com um alvo adicional que somente resolve `docker compose config` comprovou que `make` normal sobrescreve as três credenciais injetadas com as entradas vazias do arquivo. Com `make -e` as variáveis injetadas prevalecem. A configuração efetiva da API ficou idêntica à de produção. O Compose direto com as variáveis injetadas também ficou idêntico.
- O backend recompila o binário com o alvo `api-bin` e o reinício efetivo é `make restart`. Para um futuro deploy com a configuração atual, garantir a injeção das três credenciais e a precedência do ambiente (`make -e restart`), ou compilar e executar diretamente o Compose com o ambiente validado. Nenhum desses comandos de reinício foi executado.

### Túnel Cloudflare

- O token pode ser recuperado pelo API token global do MiniPC, carregado com `kcenv run "$HOME/.config/kcenv/global.env" -- ...`. Uma consulta GET ao endpoint de token do túnel existente retornou HTTP 200, e o valor coincidiu integralmente com o token ativo do container. Nenhum token foi renovado. [Endpoint oficial](https://developers.cloudflare.com/api/tunnels/token/methods/get/)
- O túnel remoto `bufunfa` estava saudável e tinha quatro conexões Cloudflare. O ingress de `bufunfa.joaogabriel.org` usa `http://web:80` e a regra final devolve 404. O DNS tem CNAME proxied para o túnel correto. [Configuração remota](https://developers.cloudflare.com/api/tunnels/config/methods/get/)
- A simulação `docker compose --profile tunnel config --format json` com o token da API produziu o mesmo token e comando do container ativo. O perfil `tunnel` precisa ser ativado ao iniciar o conector. O frontend `make web` só prepara e sobe a infraestrutura web no perfil padrão.
- O inventário criptografado da release [backup-20261221T200118Z](https://github.com/jgcl/minipc-backup/releases/tag/backup-20261221T200118Z) foi baixado e validado em memória pelo SHA-256, decifrado com a identidade age do MiniPC e consultado sem extrair arquivos. Contém as três credenciais da API, o token do túnel e `POSTGRES_PASSWORD` e `APP_PASSWORD`. Os seis valores são idênticos aos dos containers ativos, cujos IDs também coincidem com o inventário. Há uma segunda origem de recuperação, independente do chaveiro antigo e da consulta Cloudflare. O inventário contém segredos e deve permanecer criptografado.

### Validação da preparação de um deploy

| Verificação | Resultado |
| --- | --- |
| Backend e frontend no main remoto | Checkouts limpos, commits `b533707` e `996e66b`, respectivamente, iguais ao main remoto. |
| Ferramentas no MiniPC | Go 1.27.5, Node 24.23.0 e npm 11.21.3 disponíveis no PATH do Linuxbrew (`/home/linuxbrew/.linuxbrew/bin`). Uma sessão SSH comum não carrega esse diretório automaticamente. |
| Backend | Compilação Linux amd64 bem-sucedida com `go build -mod=readonly` em diretório temporário criado a partir do HEAD. |
| Frontend | `npm ci` e `npm run build` (TypeScript, testes e Vite) bem-sucedidos em diretório temporário a partir do HEAD; dist de 3 MB. |
| PostgreSQL/Flyway | Ambiente do DB igual ao Compose resolvido, credenciais Flyway coerentes e migrações 1 a 32 aplicadas com sucesso; as 32 correspondem aos arquivos SQL do checkout. Não foi aplicada migração. |
| Rede Docker | Rede externa `bufunfa-proxy` existente, com aliases `api` e `web` usados por Nginx e pelo túnel. |
| Endpoints | Pela LAN e pelo IP público da Cloudflare, `/` e `/healthz` retornaram 200, `/api/accounts` sem login retornou 401. |
| Produção após a checagem | API, DB e Nginx saudáveis e conector em execução, com os mesmos IDs. Diretórios temporários removidos. |

**Conclusão:** o novo deploy é viável, desde que a injeção das credenciais e a precedência do ambiente do Makefile sejam preservadas. O caminho antigo do chaveiro e a precedência do Makefile são riscos concretos. A recuperação por duas fontes foi comprovada, mas nenhuma entrada do chaveiro ou especificação Compose foi alterada. A nova versão de Cloudflared ainda não foi executada e não houve teste de recriação ou login Google real.

## Links
- Pai: [[MOC-Areas]]
- Relacionadas: [[midia-minipc]], [[backup-minipc]], [[painel-minipc]], [[financeiro2]]
