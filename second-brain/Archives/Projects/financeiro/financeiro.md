---
title: financeiro — app de gestão de patrimônio
aliases: [projeto financeiro, app financeiro, gestao de patrimonio]
tags: [projeto, financeiro, patrimonio, docs]
status: archived
created: 2026-11-12
updated: 2026-11-16
archived: 2026-11-16
archived_from: Projects/financeiro/financeiro.md
---
# financeiro — app de gestão de patrimônio

> Arquivado em 2026-11-16: a pasta `~/Downloads/projects/financeiro` não existe mais. O projeto atual é [[financeiro2]].

App para o usuário gerir o próprio patrimônio financeiro: cadastrar bancos e contas, registrar a saldo de cada item e acompanhar a evolução ao longo do tempo. Fica em `~/Downloads/projects/financeiro` (não é repositório git, em 2026-11-12).

## Fase atual (2026-11-12)
Refinamento da **camada de negócios**, sem construir nada (nenhum app, backend, frontend, banco ou scaffolding). A implantação será pedida depois, em outra etapa.

## Como a documentação está organizada
Os docs do projeto imitam este vault (second-brain local, dentro de `~/Downloads/projects/financeiro`):
- `docs/_index.md`: primeiro arquivo a ler; uma linha por nota (`path — keywords — descrição`).
- `docs/negocios/*.md`: regras de negócio (o quê e por quê), sem tecnologia.
- `docs/tecnico/*.md`: decisões técnicas (como), ex.: banco de dados e tipo das PKs.
- `docs/negocios/pendencias.md`: perguntas abertas, aguardando resposta do dono.
- `docs/modelos/`: as 3 planilhas atuais do dono, com dados financeiros reais (não copiar valores para os docs).
- Frontmatter, footer `## Links` e MOCs, como aqui; `bash docs/check.sh` valida.
- Regras no `AGENTS.md` da raiz do projeto (lido pelo opencode ao abrir a pasta).

## Decisões já registradas no projeto
- Cada compra registrada separadamente, com quantidade e preço (como na planilha "modelo 1"), e vendas também, para gerar histórico.
- Cotações e dólar automáticos, com digitação manual possível; os dados ficam em banco de dados, com histórico.
- Pode haver mais de uma foto do patrimônio no mesmo mês.
- Entram no escopo: carteiras detalhadas, foto do patrimônio, rendimentos recebidos, rateio de despesas e simulador de CDBs.

## Estado
O que já foi entendido das planilhas está em `docs/negocios/modelos-atuais.md`. A lista de tipos de item (conta corrente, poupança, CDB, ações, coins, FGTS, RSU vestida e a vestir) está em `docs/negocios/tipos-de-item.md`, ainda sem refinar. Os tipos serão refinados um de cada vez.

## Links
- Pai: [[MOC-Archives]]
- Relacionadas: [[financeiro2]], [[como-usar]]
