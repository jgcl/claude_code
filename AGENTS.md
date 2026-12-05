# Instruções do repositório

Antes de trabalhar neste repositório, leia o [README.md](README.md) para entender o propósito e a estrutura do projeto.

Valide toda mudança, inclusive em documentação, faça commit na branch `main` e envie à branch `main` remota com `git push origin main`. Inclua somente os arquivos da tarefa.

# Second-brain

- Antes de cada consulta ou edição de `second-brain/`, sincronize o checkout de `main` que acompanha `origin/main`. Na raiz deste repositório, rode `git pull --ff-only`. Só use o `_index.md` e as notas depois que o pull concluir. Releia o índice se ele tiver mudado desde a última consulta.
- Depois de cada edição, valide o vault, faça commit apenas dos arquivos da tarefa e rode `git push` no mesmo fluxo. Uma consulta sem alterações termina após a leitura.
- Se o push for recusado porque `origin/main` avançou, integre as novidades e tente de novo. Use `git pull --rebase` quando os commits locais forem da tarefa. Preserve alterações das duas máquinas e use push normal. Se houver conflito sem resolução segura ou falha de sincronização, informe o bloqueio e preserve o trabalho local.

## Claudinho

- Ao alterar `scripts/claudinho` ou `scripts/claudinho.zsh`, atualize a nota [`claudinho.md`](second-brain/Areas/ambiente-dev/claudinho.md) e ajuste o `_index.md` quando necessário. Valide a alteração e o vault, faça commit do código e da documentação e rode `git push` imediatamente.
