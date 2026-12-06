---
title: Bufunfa — gestão financeira pessoal
aliases: [Bufunfa, financeiro2, projeto financeiro2, financeiro 2]
tags: [projeto, financeiro, go, postgres]
status: active
created: 2026-11-16
updated: 2026-12-06
---
# Bufunfa — gestão financeira pessoal

O projeto financeiro2 passou a se chamar **Bufunfa** e roda no mini-PC. Acesse o host com `ssh dev`. Os checkouts ficam em `/Projects/bufunfa`. O endereço público é [bufunfa.joaogabriel.org](https://bufunfa.joaogabriel.org), servido pelo túnel Cloudflare `bufunfa`.

O conector `bufunfa-frontend-cloudflared-1` entrega o tráfego ao Nginx. O Nginx serve o frontend e encaminha `/api/` para `api:8081`. Em 2026-12-05, o Quick Tunnel do backend e os alvos `make tunnel`, `make tunnel-url` e `make tunnel-stop` foram removidos.

Na LAN do Xiaomi, o AdGuard resolve o mesmo domínio para `192.168.31.147`. O Caddy serve HTTPS e encaminha ao Nginx. Em 2026-12-06, com o conector público parado, `/` e `/healthz` responderam `200` pela LAN, e `/api/accounts` respondeu `401` sem sessão. Um novo login pelo Google ainda depende de internet.

No Mac, os checkouts continuam em `~/Downloads/projects/financeiro2/backend` e `~/Downloads/projects/financeiro2/frontend`. O projeto aproveitou a infraestrutura Postgres/Docker e o backend Go inicial do antigo [[financeiro]].

## Backup do banco local

No checkout do Mac, rode `make -C backend db-backup` a partir de `~/Downloads/projects/financeiro2`. O comando grava um dump PostgreSQL em formato custom no diretório local `backend/backups/`.

Em 2026-12-04, o dump `financeiro2-20261204-150513.dump` do Mac foi importado no mini-PC. O banco e o papel da aplicação se chamam `bufunfa`. O serviço `db` do Compose usa o volume `bufunfa_postgres` e roda como `bufunfa-backend-db-1`. O volume anterior, `financeiro2_pgdata`, foi preservado. A base de teste anterior permanece desativada como `bufunfa_teste_antes_20261204`.

## Onde está a documentação

No checkout do Mac, comece por `backend/docs/_index.md`. O procedimento de backup e restauração está em `backend/docs/Areas/backup/backup.md`. Consulte `backend/README.md` para os comandos e o contrato da API.

## Links
- Pai: [[MOC-Projects]]
- Relacionadas: [[financeiro]], [[como-usar]], [[roteadores]]
