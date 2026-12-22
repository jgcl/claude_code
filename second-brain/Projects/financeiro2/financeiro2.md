---
title: Bufunfa — gestão financeira pessoal
aliases: [Bufunfa, financeiro2, projeto financeiro2, financeiro 2]
tags: [projeto, financeiro, go, postgres]
status: active
created: 2026-11-16
updated: 2026-12-22
---
# Bufunfa — gestão financeira pessoal

O projeto financeiro2 passou a se chamar **Bufunfa** e roda no mini-PC. Acesse o host com `ssh dev`. Os checkouts ficam em `/Projects/bufunfa`. O endereço público é [bufunfa.joaogabriel.org](https://bufunfa.joaogabriel.org), servido pelo túnel Cloudflare `bufunfa`.

O conector `bufunfa-frontend-cloudflared-1` entrega o tráfego ao Nginx. O Nginx serve o frontend e encaminha `/api/` para `api:8081`. Em 2026-12-05, o Quick Tunnel do backend e os alvos `make tunnel`, `make tunnel-url` e `make tunnel-stop` foram removidos.

Na LAN do Xiaomi, o AdGuard resolve o mesmo domínio para `192.168.31.147`. O Caddy serve HTTPS e encaminha ao Nginx. Em 2026-12-06, com o conector público parado, `/` e `/healthz` responderam `200` pela LAN, e `/api/accounts` respondeu `401` sem sessão. Um novo login pelo Google ainda depende de internet.

Em 22/12/2026, o caminho antigo `~/Downloads/projects/financeiro2` já não existia no Mac e `~/Downloads/projects/bufunfa` não continha os checkouts do backend e do frontend. Os checkouts operacionais estão no MiniPC em `/Projects/bufunfa/backend` e `/Projects/bufunfa/frontend`. O projeto aproveitou a infraestrutura Postgres/Docker e o backend Go inicial do antigo [[financeiro]].

## Backup do banco local

No checkout do backend, o alvo `make db-backup` grava um dump PostgreSQL em formato custom no diretório `backups/`. O backup completo sob demanda do MiniPC inclui os dados financeiros do Bufunfa. Consulte [[backup-minipc]].

Em 2026-12-04, o dump `financeiro2-20261204-150513.dump` do Mac foi importado no mini-PC. O banco e o papel da aplicação se chamam `bufunfa`. Na consulta de 22/12/2026, o serviço `db` do Compose roda como `bufunfa-backend-db-1` e usa o diretório do host `/Projects/bufunfa/backend/.postgres_data`, montado em `/var/lib/postgresql` (PostgreSQL 18.7). O volume nomeado `bufunfa_postgres` era usado na configuração anterior. O volume anterior, `financeiro2_pgdata`, foi preservado. A base de teste anterior permanece desativada como `bufunfa_teste_antes_20261204`.

## Preparação de um novo deploy

Em 22/12/2026, foram simuladas as configurações e compilados os HEADs dos dois projetos em diretórios temporários. O ambiente de produção permaneceu ativo. Veja a checagem completa em [[atualizacoes-docker-minipc]].

- Backend: as credenciais de Google SSO e JWT foram localizadas e conferidas no Secret Service sob `kcenv:/Projects/bunfufa/backend` (grafia antiga). O `.env` atual tem as três chaves vazias. Uma simulação do Makefile confirmou que a invocação normal sobrescreve as variáveis injetadas. Com as credenciais no ambiente, `make -e restart` preserva a precedência necessária; o Compose direto também resolve corretamente. O diretório Linuxbrew deve estar no PATH para usar as ferramentas de build.
- Frontend: `npm ci` e `npm run build` passaram em checkout temporário. `make web` gera o dist e sobe o serviço web; o conector exige o perfil `tunnel`.
- Túnel: a API Cloudflare recuperou o token existente com HTTP 200 usando o token global do kcenv. A configuração resolve `bufunfa.joaogabriel.org` para `http://web:80` na rede externa `bufunfa-proxy`. Foi confirmado que a mesma credencial resolve o Compose com o perfil `tunnel`.
- Recuperação: o inventário criptografado do backup de 21/12/2026 contém a API, o túnel e as credenciais do banco com os mesmos valores em produção. As migrações 1 a 32 estão aplicadas. Em um deploy no mesmo host, preservar `.postgres_data`. Uma restauração completa em outro host exige recuperar o banco conforme o procedimento de backup.

## Onde está a documentação

No checkout do MiniPC, comece por `/Projects/bufunfa/backend/docs/_index.md`. O procedimento de backup e restauração está em `backend/docs/Areas/backup/backup.md`. Consulte `backend/README.md` para os comandos e o contrato da API.

## Links
- Pai: [[MOC-Projects]]
- Relacionadas: [[financeiro]], [[como-usar]], [[roteadores]], [[atualizacoes-docker-minipc]], [[backup-minipc]]
