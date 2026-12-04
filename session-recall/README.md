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
| `summarize <ids>\|--all [--yes]` | Resumo por sessão via `claude -p` ou `opencode run` (`SESSION_RECALL_SUMMARY_ENGINE=opencode`; `SESSION_RECALL_SUMMARY_MODEL` troca o modelo). Sem `--yes` só mostra o plano. |

- **Motor do resumo**: `SESSION_RECALL_SUMMARY_ENGINE=claude` (padrão) usa `claude -p --no-session-persistence`; `=opencode` usa `opencode run --archived --format json` com o modelo de `SESSION_RECALL_SUMMARY_MODEL` (padrão `openrouter/deepseek/deepseek-v4.1-flash`). Não precisa de crédito da Anthropic no modo opencode.
- **Hook SessionEnd** (só no Claude Code): em background, roda `sync --quiet --hook --embed`: indexa, resume a sessão que acabou e gera os vetores do que for novo (inclusive o resumo; precisa do modelo já baixado, senão só avisa e segue) (1 chamada por sessão; pula sessões com menos de 800 caracteres de texto). O resumo roda com `SESSION_RECALL_SKIP=1` (e, no claude, `--no-session-persistence`), então não dispara o hook de novo; no modo opencode a sessão nasce `--archived` e por isso não entra no índice. Sessões antigas só com `summarize --all --yes`.
- **Skill / CLAUDE.md global**: o second-brain é a fonte primária e o indexador a secundária. A busca (`search`/`show`) roda quando você pede ou como fallback automático quando o vault não cobre o assunto; `sync --embed` e `summarize --yes` manual só depois do seu OK.
- **Vetores**: só de título/índice e resumo (cada sessão tem ~2 chunks vetorizados); o texto da conversa é só BM25. Medido em 2026-11-12 (10 consultas): vetor sobre trechos crus dava top3 6/10 com RRF; só título+resumo deu 10/10 (1º lugar 7/10 contra 5/10 do BM25). Modelos maiores (`mpnet`, 1 GB) não ajudaram. Opcionais. Sem `fastembed`, o script se relança com `uv run --with fastembed` (Python 3.12, `SESSION_RECALL_UV_PYTHON`). Modelo padrão `paraphrase-multilingual-MiniLM-L12-v2` (~220 MB, baixa na 1ª vez para `~/.session-recall/models`, `SESSION_RECALL_MODELS` troca; `SESSION_RECALL_MODEL` troca). O primeiro `--embed` é lento (medido: ~6 min para ~2,6 mil chunks com `bge-small` em CPU); os seguintes só embedam o que é novo.
- **Dados**: `~/.session-recall/index.db` (chmod 600; contém o texto das sessões, inclusive segredos que você tenha digitado). Sessões ficam no índice mesmo se o Claude apagar o transcrito; notas removidas saem do índice.
- **OpenCode**: lê o schema v2 (`session_v2`/`session_message`). Sessões arquivadas (`time_archived`) ficam fora do índice — é onde o `summarize` no modo opencode cria as sessões dele. **Codex**: não testado com dados reais (formato `rollout-*.jsonl` coberto só por fixture).

## Testes
`python3 -m unittest discover -s tests`

## Limites conhecidos
- Busca vetorial é varredura linear em Python puro (ok até ~50 mil chunks).
- Chunks de ~1000 caracteres; modelos MiniLM truncam em torno de 128 tokens.
- Resumo existente não é invalidado se a sessão crescer depois.
