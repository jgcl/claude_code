---
title: zsh autocomplete (completions + autosuggestions)
aliases: [autocomplete do zsh, zsh-autosuggestions, zsh-completions, compinit, zcompdump]
tags: [zsh, homebrew, terminal, runbook]
status: active
created: 2026-11-12
updated: 2026-11-12
---
# zsh autocomplete (completions + autosuggestions)

Instalado via Homebrew em 2026-11-12, configurado para não atrasar a abertura do terminal (login `zsh -i` em ~0,27 s).

## Instalação
```bash
brew install zsh-autosuggestions zsh-completions
```
Versões na instalação: zsh-autosuggestions 0.7.1, zsh-completions 0.36.0 (nvm 0.41.0 também via brew).
Arquivos: `/opt/homebrew/share/zsh-autosuggestions/zsh-autosuggestions.zsh`, `/opt/homebrew/share/zsh-completions`, `/opt/homebrew/share/zsh/site-functions`. Cache do compinit: `~/.zcompdump`.

## O que está no `~/.zshrc` (bloco "zsh completions + autosuggestions", fim do arquivo)
```zsh
typeset -gU fpath          # -g obrigatório (ver Problemas)
fpath=(/opt/homebrew/share/zsh-completions /opt/homebrew/share/zsh/site-functions $fpath)
autoload -Uz compinit
compinit -C                # usa o cache sem conferir: prompt na hora
[[ -n ~/.zcompdump(#qN.mh+24) ]] && ( compinit -i ) &>/dev/null &!   # refaz o cache em background só se tiver >24h
ZSH_AUTOSUGGEST_USE_ASYNC=1
ZSH_AUTOSUGGEST_BUFFER_MAX_SIZE=20
source /opt/homebrew/share/zsh-autosuggestions/zsh-autosuggestions.zsh   # sempre por último
```
- `compinit -C` pula a checagem do cache, daí a abertura rápida.
- `( ... ) &>/dev/null &!` roda no subshell, descarta saída e `&!` joga pro background já com disown (sem `[1] 12345`, sobrevive ao fechar a aba). Vale a partir do próximo terminal.
- Também troquei `$(brew --prefix nvm)` por `/opt/homebrew/opt/nvm` nas linhas do nvm (o `brew --prefix` era lento, rodava 2x por shell).

## Problemas e correções
- **Tab quebrou, completion estranho ou cache corrompido** (abas abertas ao mesmo tempo gravando o cache): apague o arquivo e abra outro terminal, ele é recriado.
  ```bash
  rm -f ~/.zcompdump ~/.zcompdump.zwc
  ```
- **`compinit: insecure directories, run compaudit for list`**:
  ```bash
  chmod go-w /opt/homebrew/share
  rm -f ~/.zcompdump
  ```
  (`compaudit` lista os diretórios problemáticos.)
- **`compinit: function definition file not found`**: `fpath` ficou vazio. Acontece se `typeset -U fpath` estiver sem `-g` e o `.zshrc` for recarregado via `source` dentro de uma função (ex.: reload do claudinho). Use `typeset -gU fpath`.
- **Sugestão cinza não aparece**: confirme que o `source .../zsh-autosuggestions.zsh` é a última linha do `.zshrc` e abra um terminal novo.
- **Completion de um comando recém-instalado não aparece**: o cache só se renova após 24 h. Force com `rm -f ~/.zcompdump` e abra outro terminal.

## Medir a abertura
```bash
time zsh -i -c exit
```

## Links
- Pai: [[MOC-Areas]]
