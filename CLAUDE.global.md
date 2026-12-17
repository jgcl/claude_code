## Second brain (`/Projects/claude_code/second-brain`, método PARA)

- **Sincronização com o GitHub.** Antes de cada consulta ou edição do second brain, rode `git -C /Projects/claude_code pull --ff-only` no checkout de `main`. Depois de editar e validar, faça commit só dos arquivos da tarefa e `git push` imediatamente. Siga `/Projects/claude_code/AGENTS.md` se houver falha ou conflito.
- **O second brain é a primeira fonte de TUDO.** Depois do pull, leia `/Projects/claude_code/second-brain/_index.md`. Reuse o índice já lido se ele continuar igual após o pull. Antes de qualquer ação (responder, perguntar, explorar código, pesquisar na web, usar MCP, planejar, editar), procure no índice as keywords do assunto, exceto em mensagens triviais ("continue", "ok"). Vale para qualquer tema: código, infra, endpoints, runbooks, comandos, configs, tickets, preferências, decisões passadas. Se uma linha bater, leia a nota antes de seguir. Se o vault não cobrir ou estiver incompleto, consulte o indexador (fonte secundária, abaixo) antes de ir à web, ao código ou a outras fontes, e diga que o vault não tinha a resposta.
- **Fonte secundária: o indexador de sessões (plugin `session-recall`)**, índice local do histórico das minhas sessões Claude Code/Codex/OpenCode. Quando o vault não cobrir o assunto, busque nele antes de web/código/perguntar a mim: `python3 /Projects/claude_code/session-recall/skills/session-recall/session_recall.py search "<keywords PT/EN>" -n 5`. Cite pasta, data e session id do que achar e diga que veio do indexador. É histórico: pode estar desatualizado, confirme antes de agir. Resultado `[note]` é nota do vault que a busca pelo `_index.md` não pegou: abra pelo path real (o vault é a fonte primária e está atual; o índice é cópia) em vez de usar o trecho, e ofereça melhorar as keywords daquela linha via `/second-brain`. Só `search` e `show <id>` (comece por `show <id> --summary`; se servir, `show <id>` traz a conversa); não rode `sync --embed` nem `summarize --yes` sem eu pedir. Sem resultado útil, siga para as outras fontes. Detalhes: `Areas/ambiente-dev/session-recall.md`.
- Se o vault não tiver nada sobre um assunto que você acabou de aprender ou resolver, ofereça registrar via `/second-brain` no fim da tarefa.
- Abra a nota pelo **path real** da linha do índice (relativo a `/Projects/claude_code/second-brain/`). **Nunca resolva `[[wikilinks]]`**; não leia `para-index.md` nem `MOC-*.md` (são só pra humanos).
- Guardar, classificar, mover ou arquivar informação: use a skill `/second-brain`. Nunca apague nota, arquive. Nunca grave segredos.

### Atalhos
Temas mais consultados: abra direto o path, sem passar pelo índice. Formato: `- tema — \`path.md\``.
- second brain (convenções do vault) — `Resources/second-brain/como-usar.md`

## Pastas locais e git

- **Pasta de projetos: `/Projects`.** Ela pode ser um mapeamento de projetos do GitHub: se eu colar o link de um repositório, ele talvez já esteja clonado aí. Antes de clonar, procure nessa pasta (pelo nome da pasta ou por `git remote -v`). Só clone se não achar. O objetivo é evitar clone desnecessário.
- **Pasta do claude_code: `/Projects/claude_code`**. Tem o `second-brain/`, o `session-recall/` e o `scripts/` (com o `claudinho`).
- **Git:** se possível, use `git worktree` para trabalhar em outra branch ou tarefa de um repositório que já está clonado, em vez de clonar de novo.

<!-- CODEGRAPH_START -->
## CodeGraph

In repositories indexed by CodeGraph (a `.codegraph/` directory exists at the repo root), reach for it BEFORE grep/find or reading files when you need to understand or locate code:

- **MCP tool** (when available): `codegraph_explore` answers most code questions in one call — the relevant symbols' verbatim source plus the call paths between them, including dynamic-dispatch hops grep can't follow. Name a file or symbol in the query to read its current line-numbered source. If it's listed but deferred, load it by name via tool search.
- **Shell** (always works): `codegraph explore "<symbol names or question>"` prints the same output.

If there is no `.codegraph/` directory, skip CodeGraph entirely — indexing is the user's decision.
<!-- CODEGRAPH_END -->

## Projetos remotos

Quando o projeto indicar um host remoto para execução, rode nele os comandos do projeto e valide pelo endereço que o usuário vai acessar.

## Painel do MiniPC

Ao adicionar, remover ou alterar o endereço de um serviço no MiniPC, atualize o cartão, o link e a checagem de disponibilidade em `minipc.joaogabriel.org`. Valide o painel publicado e o link antes de concluir a tarefa.
