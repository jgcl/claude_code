---
title: Atualizar Python e Go no Mac (Homebrew)
aliases: [atualizar python, atualizar golang, upgrade go, upgrade python, go via homebrew]
tags: [python, go, golang, homebrew, uv, runbook]
status: active
created: 2026-11-12
updated: 2026-11-12
---
# Atualizar Python e Go no Mac (Homebrew)

Fonte: verificado na própria máquina em 2026-11-12 (`which -a`, `brew list`, `go version`), não vem de documentação externa.

## Python
Instalado via Homebrew (`python@3.15`, em `/opt/homebrew/bin/python3`). Também existe o `/usr/bin/python3` do sistema, que não se atualiza por aqui.
```bash
brew update && brew upgrade python@3.15
```
- O formula é por minor: o `upgrade` só pega patches da 3.15. Para uma minor nova, `brew install python@3.xx`.
- `uv` (via brew) gerencia Pythons por projeto: `uv python install <versão>`.

## Go
Antes vinha do instalador oficial `.pkg` em `/usr/local/go`, e o `brew upgrade` não atualiza esse caminho. Em 2026-11-12 foi migrado para o Homebrew:
```bash
sudo rm -rf /usr/local/go && brew install go
```
Resultado: `/opt/homebrew/bin/go`, `go1.27.4 darwin/arm64`, `GOROOT=/opt/homebrew/Cellar/go/1.27.4/libexec`, `/usr/local/go` não existe mais.

Atualizar daqui em diante:
```bash
brew upgrade go
```

## Verificar
```bash
which -a go python3
go version && python3 --version
brew outdated go python@3.15   # sem saída = tudo atualizado
```
Se o shell ainda apontar para o caminho antigo: `hash -r` ou abrir um terminal novo.

## Links
- Pai: [[MOC-Areas]]
- Relacionadas: [[zsh-autocomplete]]
