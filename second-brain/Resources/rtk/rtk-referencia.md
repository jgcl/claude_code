---
title: RTK (Rust Token Killer) — referência
aliases: [rtk, rtk gain, rtk proxy, Rust Token Killer]
tags: [rtk, cli, tokens]
status: active
created: 2026-11-12
updated: 2026-11-12
---
# RTK (Rust Token Killer)

Proxy de CLI que economiza 60-90% de tokens em operações de desenvolvimento. O hook `PreToolUse` (`rtk hook claude`, no `~/.claude/settings.json`) reescreve os comandos Bash sozinho: `git status` vira `rtk git status`.

## Meta comandos (chamar `rtk` direto)
```bash
rtk gain              # analytics de economia de tokens
rtk gain --history    # histórico de comandos com economia
rtk discover          # analisa o histórico do Claude Code atrás de oportunidades perdidas
rtk bypass <cmd>      # executa o comando cru, sem filtro (depuração); rtk proxy <cmd> é alias obsoleto
```

## Verificar instalação
```bash
rtk --version         # deve mostrar: rtk X.Y.Z
rtk gain              # deve funcionar (não "command not found")
which rtk             # confere o binário certo
```
Colisão de nome: se `rtk gain` falhar, pode ter instalado o reachingforthejack/rtk (Rust Type Kit) no lugar.

## Ativar no OpenCode
O hook do Claude Code (`~/.claude/settings.json`) não vale no OpenCode: lá `git status` sai cru, sem reescrita. O `@RTK.md` do CLAUDE.md é só texto de contexto, quem reescreve é o hook/plugin. Instruções oficiais (README do rtk-ai/rtk):
```bash
rtk init -g --opencode      # instala ~/.config/opencode/plugins/rtk.ts (precisa OpenCode >= 1.18.29)
rtk init -g --opencode --dry-run   # só mostra o que faria
rtk init --show             # confere: "OpenCode: plugin installed"
```
- Reiniciar o OpenCode depois. Teste: `git status` num repo deve sair compacto (`* No commits yet on main`, `?? a.txt`); `rtk bypass git status` mostra o cru.
- Verificado em 2026-11-12 (rtk 1.2.0, OpenCode v2.2.7): antes do plugin saída crua, depois compacta.
- O hook só pega chamadas da ferramenta Bash; `Read`, `Grep` e `Glob` do agente não passam por ele.
- No zsh interativo não há reescrita (`git status` sai cru); só dentro do agente.

## Links
- Pai: [[MOC-Resources]]
- Relacionadas: [[opencode-le-claude-md]], [[opencode-plugin-crg-falha]]
