---
title: opencode lê o CLAUDE.md global (instructions)
aliases: [opencode claude.md, opencode agents.md, instructions opencode]
tags: [opencode, claude-code, config, runbook]
status: active
created: 2026-11-12
updated: 2026-11-12
---
# opencode lê o CLAUDE.md global (instructions)

## Regra
- opencode V2 reconhece só `AGENTS.md` (global em `~/.config/opencode/AGENTS.md` e por projeto). **Não usa `CLAUDE.md` nem como fallback**, mesmo sem `AGENTS.md`.
- Claude Code lê só `CLAUDE.md`, nunca `AGENTS.md`. Para reaproveitar, `@AGENTS.md` dentro do `CLAUDE.md`.

## Solução aplicada (2026-11-12)
Em `~/.config/opencode/opencode.json`: `"instructions": ["~/.claude/CLAUDE.md"]`. Aceita caminho com `~/`, glob e URL; carrega depois dos `AGENTS.md`. Config recarrega ao salvar (ou `/reload`). Confirmado: o conteúdo do `CLAUDE.md` apareceu no contexto do opencode em seguida.

## Limites
- `@RTK.md` dentro do `CLAUDE.md` não é expandido pelo opencode (vira texto). Para o RTK, adicionar `~/.claude/RTK.md` em `instructions`.
- O hook que injeta o `_index.md` do second-brain no início da sessão só existe no Claude Code. No opencode o modelo precisa dar `Read` no índice.
- Eu havia afirmado antes (de memória, doc V1) que havia fallback para `CLAUDE.md`: errado para V2. Conferir sempre em opencode.ai/docs/instructions.

## Links
- Pai: [[MOC-Areas]]
- Relacionadas: [[opencode-plugin-crg-falha]], [[claudinho]]
