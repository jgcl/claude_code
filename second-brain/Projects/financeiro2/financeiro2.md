---
title: Bufunfa — gestão financeira pessoal
aliases: [Bufunfa, financeiro2, projeto financeiro2, financeiro 2]
tags: [projeto, financeiro, go, postgres]
status: active
created: 2026-11-16
updated: 2026-12-04
---
# Bufunfa — gestão financeira pessoal

O projeto financeiro2 passou a se chamar **Bufunfa** e está disponível no mini-PC. Acesse o host com `ssh dev`. Os checkouts do mini-PC ficam em `/Projects/bunfufa`.

No Mac, os checkouts continuam em `~/Downloads/projects/financeiro2/backend` e `~/Downloads/projects/financeiro2/frontend`. O projeto aproveitou a infraestrutura Postgres/Docker e o backend Go inicial do antigo [[financeiro]].

## Backup do banco local

No checkout do Mac, rode `make -C backend db-backup` a partir de `~/Downloads/projects/financeiro2`. O comando grava um dump PostgreSQL em formato custom no diretório local `backend/backups/`.

Em 2026-12-04, o dump `financeiro2-20261204-150513.dump` do Mac foi importado no banco `financeiro2` do contêiner `bunfufa-db` no mini-PC. A API foi reiniciada e o `/healthz` respondeu com sucesso. A base de teste anterior permanece desativada no Postgres como `bunfufa_teste_antes_20261204`.

## Onde está a documentação

No checkout do Mac, comece por `backend/docs/_index.md`. O procedimento de backup e restauração está em `backend/docs/Areas/backup/backup.md`. Consulte `backend/README.md` para os comandos e o contrato da API.

## Links
- Pai: [[MOC-Projects]]
- Relacionadas: [[financeiro]], [[como-usar]]
