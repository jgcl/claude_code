---
title: Second brain — como usar
aliases: [convenções do vault, PARA how-to]
tags: [meta]
status: active
created: 2026-11-12
updated: 2026-12-05
---
# Second brain — como usar

Vault PARA em `~/Dropbox/claude_code/second-brain`. Fluxo completo na skill `/second-brain`.

## Regras
- **Sincronização com o GitHub.** Antes de consultar ou editar, rode `git -C ~/Dropbox/claude_code pull --ff-only` no checkout de `main`. Depois de editar e validar, faça commit da tarefa e `git push` imediatamente. O fluxo compartilhado está no `AGENTS.md` da raiz do repositório.
- **Mudanças em projetos.** Atualize a nota relevante no second-brain a cada mudança. Valide e faça commit e push nos repositórios alterados, incluindo o vault.
- **Índice.** Depois do pull, leia `_index.md` e abra a nota pelo path real. Nunca resolva `[[wikilinks]]`.
- **Pergunta única:** "isso é acionável agora?" Sim + fim definido = Projects. Sim + sem fim = Areas. Não, mas vale guardar = Resources. Inativo ou concluído = Archives.
- **Nunca apagar, sempre arquivar.**
- **Nome de arquivo:** kebab-case, único no vault inteiro (os wikilinks resolvem por nome, então mover não quebra link).
- **Segredos:** não gravar tokens ou senhas. Guardar só onde estão (ex.: "item X no gerenciador de senhas").
- **Verificar:** `bash ~/.claude/skills/second-brain/check.sh` (índice, footers, nomes únicos, atalhos).

## Links
- Pai: [[MOC-Resources]]
