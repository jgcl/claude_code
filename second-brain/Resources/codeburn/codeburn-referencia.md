---
title: CodeBurn, referência
aliases: [codeburn, CodeBurn, codeburn-app]
tags: [codeburn, cli, tokens, homebrew]
status: active
created: 2026-11-12
updated: 2026-11-12
---
# CodeBurn

CLI que mostra onde vão os tokens (e o custo) das ferramentas de IA de código: por tarefa, ferramenta, modelo e projeto. Site: https://codeburn.app/

## Instalação (feita em 2026-11-12)
```bash
brew install codeburn        # formula, CLI, versão 0.9.28, depende de node
which codeburn               # /opt/homebrew/bin/codeburn
codeburn --version
```
Existe também o cask `codeburn-app` (app desktop CodeBurn.app). Não instalado.

## Comandos principais
```bash
codeburn today        # dashboard de hoje
codeburn month        # dashboard do mês
codeburn status       # resumo compacto (hoje + mês)
codeburn report       # dashboard interativo
codeburn optimize     # acha desperdício de tokens e sugere correções
codeburn export       # exporta uso em CSV ou JSON
codeburn update       # atualiza CLI, menubar e app desktop
codeburn --help       # lista completa (budget, plan, price-override, devices...)
```

## Links
- Pai: [[MOC-Resources]]
- Relacionadas: [[rtk-referencia]]
