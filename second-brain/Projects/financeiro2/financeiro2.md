---
title: financeiro2 — CRUD financeiro (Go + Postgres)
aliases: [projeto financeiro2, financeiro 2]
tags: [projeto, financeiro, go, postgres]
status: active
created: 2026-11-16
updated: 2026-11-16
---
# financeiro2 — CRUD financeiro (Go + Postgres)

App de gestão financeira pessoal em `~/Downloads/projects/financeiro2` (não é repositório git, em 2026-11-16). Evolução do [[financeiro]], mas projeto novo: só a infra Postgres/Docker e o backend Go simples vieram de lá, sem tabelas nem decisões de domínio.

## O que já existe
CRUD completo com API JSON e telas HTML server-rendered para: contas, bancos, contas bancárias, ledger (saldo), renda fixa, renda variável (com importação B3), previdência privada, RSUs e cotações (Yahoo/Binance, com lançamento manual). Postgres 18 + Flyway, migrations V1..V12. Sem autenticação.

## Onde está a documentação
O projeto tem **second brain local** em `docs/`, com a mesma estrutura deste vault (`_index.md`, PARA, MOCs, `check.sh`):
- `docs/_index.md`: primeiro arquivo a ler.
- `docs/Areas/`: `banco`, `infra`, `backup`.
- `docs/Resources/`: `arquitetura`, `decisoes`, `design-system`, `makefile`.
- `docs/Projects/`: `todos`.
- `README.md` da raiz: quick start + contrato da API. `AGENTS.md`: regras duras (nunca destruir dados, migration nova, sem git).

## Links
- Pai: [[MOC-Projects]]
- Relacionadas: [[financeiro]], [[como-usar]]
