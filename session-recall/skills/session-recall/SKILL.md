---
name: session-recall
description: >
  Busca nas sessões antigas do Claude Code, Codex e OpenCode e nas notas .md do usuário
  (índice local SQLite FTS5). Fonte SECUNDÁRIA: o second-brain vem primeiro. Use quando o
  usuário pedir para procurar, lembrar ou retomar algo de sessões/conversas passadas
  ("em que sessão eu fiz X", "acha aquela conversa sobre Y", "/session-recall ..."), ou
  quando o second-brain não cobrir o assunto, antes de ir à web ou ao código.
---

# session-recall

Script (mesma pasta deste SKILL.md): `session_recall.py`. Rode com `python3 <base dir do skill>/session_recall.py <comando>`.

## Regras
- Ordem das fontes: 1) second-brain (`_index.md`), 2) este indexador, 3) web/código. Só busque aqui depois que o vault não cobrir, ou quando o usuário pedir explicitamente. Fora disso, não busque.
- `search` e `show` podem rodar sozinhos nesse fallback. `sync --embed` e `summarize --yes` só com OK do usuário (o resumo automático do hook SessionEnd é a única exceção).
- O hook SessionEnd mantém o índice em dia; rode `sync` (barato) antes de buscar só se o assunto for desta semana. Resultados são histórico: confirme antes de agir.
- Resultado `[note]` é nota do second-brain (fonte primária) que a busca pelo `_index.md` não pegou: abra o arquivo pelo path (o índice é cópia, pode estar defasado) e ofereça melhorar as keywords da linha no `_index.md` via `/second-brain`.
- Em cada resultado, mostre ao usuário: **pasta, data, session id e o comando de resume**. Para nota, o caminho do arquivo.

## Comandos
- `sync [--embed]`: atualiza o índice (o hook SessionEnd usa `sync --hook`, que também resume a sessão que acabou (motor `claude -p` ou `opencode run`, ver abaixo), autorizado pelo usuário só para esse caso). `--embed` gera vetores (fastembed via `uv`, baixa ~220 MB de modelo na primeira vez): só com OK do usuário.
- `stats`: contagens do índice, resumos pendentes e último sync. `sync --full` reindexa tudo (resumos ficam).
- `search "<consulta>" [-n 10]`: BM25 e, se houver vetores, fusão RRF.
- `show <id> --summary`: só o resumo completo. Comece por aqui; se for o que o usuário procura, `show <id>` traz a conversa (prefixo do id basta; `--max 0` para tudo).
- `summarize <id>... | --all`: resumo manual de sessões antigas via `claude -p` (padrão) ou `opencode run` (`SESSION_RECALL_SUMMARY_ENGINE=opencode`, modelo de `SESSION_RECALL_SUMMARY_MODEL`). Custa tokens/créditos.
  1. Rode **sem** `--yes`: mostra quantas sessões e o tamanho.
  2. Passe esse plano ao usuário e espere o OK.
  3. Só então rode de novo com `--yes`. Nunca chame `--yes` sem o OK. A autorização do hook SessionEnd não cobre `summarize --all` nem sessões antigas.

## Notas
Defina `SESSION_RECALL_NOTES_DIR` (ex.: o vault do second brain) para indexar notas `.md`; a linha do `_index.md` vira o resumo da nota. Sem a variável, notas são ignoradas.
