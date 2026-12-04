---
title: Bunfufa — gestão financeira pessoal
aliases: [Bunfufa, financeiro2, projeto financeiro2, financeiro 2]
tags: [projeto, financeiro, go, postgres]
status: active
created: 2026-11-16
updated: 2026-12-04
---
# Bunfufa — gestão financeira pessoal

O projeto financeiro2 passou a se chamar **Bunfufa** e está disponível no mini-PC. Acesse o host com `ssh dev`.

No Mac, os checkouts continuam em `~/Downloads/projects/financeiro2/backend` e `~/Downloads/projects/financeiro2/frontend`. O projeto aproveitou a infraestrutura Postgres/Docker e o backend Go inicial do antigo [[financeiro]].

## Backup do banco local

No checkout do Mac, rode `make -C backend db-backup` a partir de `~/Downloads/projects/financeiro2`. O comando grava um dump PostgreSQL em formato custom no diretório local `backend/backups/`. O dump do banco local será usado em uma importação posterior no mini-PC.

## Onde está a documentação

No checkout do Mac, comece por `backend/docs/_index.md`. O procedimento de backup e restauração está em `backend/docs/Areas/backup/backup.md`. Consulte `backend/README.md` para os comandos e o contrato da API.

## Links
- Pai: [[MOC-Projects]]
- Relacionadas: [[financeiro]], [[como-usar]]
