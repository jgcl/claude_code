---
title: Second brain — como usar
aliases: [convenções do vault, PARA how-to]
tags: [meta]
status: active
created: 2026-11-12
updated: 2026-11-12
---
# Second brain — como usar

Vault PARA em `~/Dropbox/claude_code/second-brain`. Fluxo completo na skill `/second-brain`.

## Regras
- **Claude lê `_index.md` primeiro**, com um Read, e abre a nota pelo path real. Nunca resolve `[[wikilinks]]`.
- **Pergunta única:** "isso é acionável agora?" Sim + fim definido = Projects. Sim + sem fim = Areas. Não, mas vale guardar = Resources. Inativo ou concluído = Archives.
- **Nunca apagar, sempre arquivar.**
- **Nome de arquivo:** kebab-case, único no vault inteiro (os wikilinks resolvem por nome, então mover não quebra link).
- **Segredos:** não gravar tokens ou senhas. Guardar só onde estão (ex.: "item X no gerenciador de senhas").
- **Verificar:** `bash ~/.claude/skills/second-brain/check.sh` (índice, footers, nomes únicos, atalhos).

## Links
- Pai: [[MOC-Resources]]
