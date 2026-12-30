# session-recall

Plugin do Claude Code: índice local (SQLite FTS5) das suas sessões do Claude Code (`~/.claude/projects`), Codex (`~/.codex/sessions`) e OpenCode (`opencode.db`), mais notas `.md` de uma pasta. Busca híbrida (BM25 + vetores opcionais, fundidos por RRF) que devolve pasta, data, session id e o comando de resume.

## Instalar
```
/plugin marketplace add ~/Dropbox/claude_code/session-recall
/plugin install session-recall@session-recall
```
Notas: `export SESSION_RECALL_NOTES_DIR=~/Dropbox/claude_code/second-brain` (a linha do `_index.md` vira o resumo da nota). Sem a variável, notas são ignoradas.

## Uso (CLI: `python3 skills/session-recall/session_recall.py ...`)
| Comando | O que faz |
|---|---|
| `sync [--embed] [--full] [--quiet] [--hook]` | Indexa incrementalmente (stamp por arquivo). `--full` reindexa tudo (resumos ficam). `--embed` gera vetores. `--hook` (SessionEnd): lê o JSON do stdin e resume a sessão que acabou. |
| `stats` | Docs por fonte, resumos pendentes, chunks/vetores, último sync. |
| `search "<consulta>" [-n 10]` | BM25 + vetores (se existirem), RRF k=60. |
| `show <id> [--summary] [--max N]` | Resumo completo + conteúdo indexado (prefixo do id basta). `--summary`: só o resumo. |
| `summarize <ids>\|--all [--yes]` | Resumo por sessão via `claude -p`, `opencode run` ou `codex exec`. Sem `--yes` só mostra o plano. |

- **Motor do resumo**: `SESSION_RECALL_SUMMARY_ENGINE=claude` (padrão) usa `claude -p --no-session-persistence`; `=opencode` usa `opencode run --archived --format json` com o modelo de `SESSION_RECALL_SUMMARY_MODEL` (padrão `openrouter/deepseek/deepseek-v4.1-flash`). Não precisa de crédito da Anthropic no modo opencode.
- Com `SESSION_RECALL_SUMMARY_ENGINE=codex`, o resumo usa `codex exec --ephemeral` com `gpt-6-luna` por padrão. O Codex usa a conta autenticada e envia a transcrição à OpenAI. A execução ignora a configuração do usuário e desativa hooks, shell, plugins e apps.
- O hook `SessionEnd` do Claude Code roda `sync --quiet --hook --embed` em segundo plano. Ele resume sessões com pelo menos 800 caracteres e gera vetores quando o modelo local está disponível.
- No Codex, o hook `SessionEnd` deve repassar o JSON de entrada para `SESSION_RECALL_SUMMARY_ENGINE=codex python3 skills/session-recall/session_recall.py sync --quiet --hook` em segundo plano. Cada sessão do Codex com texto recebe um resumo, inclusive as curtas. Ao encerrar uma sessão retomada, o hook atualiza o resumo.
- O resumo roda com `SESSION_RECALL_SKIP=1`. O Claude usa `--no-session-persistence`, o OpenCode usa `--archived` e o Codex usa `--ephemeral` para manter a chamada de resumo fora do índice.
- **Skill / CLAUDE.md global**: o second-brain é a fonte primária e o indexador a secundária. A busca (`search`/`show`) roda quando você pede ou como fallback automático quando o vault não cobre o assunto; `sync --embed` e `summarize --yes` manual só depois do seu OK.
- **Vetores**: só de título/índice e resumo (cada sessão tem ~2 chunks vetorizados); o texto da conversa é só BM25. Medido em 2026-11-12 (10 consultas): vetor sobre trechos crus dava top3 6/10 com RRF; só título+resumo deu 10/10 (1º lugar 7/10 contra 5/10 do BM25). Modelos maiores (`mpnet`, 1 GB) não ajudaram. Opcionais. Sem `fastembed`, o script se relança com `uv run --with fastembed` (Python 3.12, `SESSION_RECALL_UV_PYTHON`). Modelo padrão `paraphrase-multilingual-MiniLM-L12-v2` (~220 MB, baixa na 1ª vez para `~/.session-recall/models`, `SESSION_RECALL_MODELS` troca; `SESSION_RECALL_MODEL` troca). O primeiro `--embed` é lento (medido: ~6 min para ~2,6 mil chunks com `bge-small` em CPU); os seguintes só embedam o que é novo.
- **Dados**: `~/.session-recall/index.db` (chmod 600; contém o texto das sessões, inclusive segredos que você tenha digitado). Sessões ficam no índice mesmo se o Claude apagar o transcrito; notas removidas saem do índice.
- O OpenCode lê o schema v2 (`session_v2`/`session_message`) e ignora sessões arquivadas (`time_archived`). O Codex lê os arquivos `rollout-*.jsonl` e usa o primeiro registro `session_meta` para identificar cada sessão.

## Testes
`python3 -m unittest discover -s tests`

## Limites conhecidos
- Busca vetorial é varredura linear em Python puro (ok até ~50 mil chunks).
- Chunks de ~1000 caracteres; modelos MiniLM truncam em torno de 128 tokens.
- Resumo existente não é invalidado se a sessão crescer depois.
