---
title: session-recall (índice e busca das sessões + resumo automático)
aliases: [session recall, indexador de sessões, indexador, busca nas sessões, recall de sessões]
tags: [claude-code, plugin, sqlite, fts5, hook, runbook]
status: active
created: 2026-11-12
updated: 2026-11-13
---
# session-recall (índice e busca das sessões + resumo automático)

Plugin próprio do Claude Code, criado e instalado em 2026-11-12 (escopo user; versão atual 0.3.2). Indexa num SQLite FTS5 local as sessões do Claude Code (`~/.claude/projects`), do Codex (`~/.codex/sessions`, ainda não existe na máquina) e do OpenCode (`~/.local/share/opencode/opencode.db`, schema v2), mais as notas `.md` do second brain. Cada resultado de busca traz pasta, data, session id e o comando de resume.

## Onde fica
- Código-fonte: `~/Dropbox/claude_code/session-recall/` (README.md tem o resumo completo). Script: `skills/session-recall/session_recall.py` (só stdlib). Testes: `python3 -m unittest discover -s tests`.
- Instalado via marketplace local: `claude plugin marketplace add ~/Dropbox/claude_code/session-recall` e `claude plugin install session-recall@session-recall`.
- Modelo de vetores (MiniLM, ~240 MB): `~/.session-recall/models` (desde a 0.3.1; o padrão do fastembed é a pasta temporária do macOS, que o sistema pode limpar). `SESSION_RECALL_MODELS` troca o caminho.
- Índice: `~/.session-recall/index.db` (chmod 600). Contém o texto das sessões, inclusive segredos que tenham sido digitados.
- Variável `SESSION_RECALL_NOTES_DIR` definida no bloco `env` de `~/.claude/settings.json`, apontando para o vault do second brain. A linha do `_index.md` vira o resumo de cada nota.

## O que acontece sozinho
- Motor do resumo (desde a 0.3.2, 2026-11-13): `SESSION_RECALL_SUMMARY_ENGINE=claude` (padrão) usa `claude -p`; `=opencode` usa `opencode run --archived --format json` com `SESSION_RECALL_SUMMARY_MODEL` (padrão `openrouter/deepseek/deepseek-v4.1-flash`), sem precisar de crédito da Anthropic. O `claudinho` exporta `opencode`. Testado de ponta a ponta com DeepSeek V4.1 Flash via OpenRouter em 2026-11-13.
- Hook `SessionEnd` (só no Claude Code): em background roda `sync --quiet --hook`. Indexa o que mudou, resume a sessão que acabou pelo motor acima (1 chamada por sessão; pula sessões com menos de 800 caracteres de texto).
- Desde a 0.2.5 o hook também roda com `--embed`: gera os vetores do que for novo (conversa e resumo), depois do resumo. Sem modelo baixado ou sem `uv`, só avisa e segue (a busca textual continua). Antes disso, vetores só com `sync --embed` manual.
- O filho do resumo roda com `SESSION_RECALL_SKIP=1`; no modo claude também com `--no-session-persistence`, então não dispara o hook de novo nem gera transcrito. No modo opencode a sessão nasce `--archived` (coluna `time_archived`) e o índice ignora sessões arquivadas, então ela não polui a busca.
- Sessões antigas (78 sem resumo em 2026-11-12, ~300 mil tokens de entrada) não são resumidas sozinhas: só com `summarize --all --yes`, depois de ver o plano rodando sem `--yes`.
- Hierarquia de fontes (regra no `~/.claude/CLAUDE.md` global, decidida em 2026-11-12): o second-brain é a fonte primária e o indexador a secundária. Quando o vault não cobre o assunto, o Claude roda `search` no indexador sozinho antes de ir à web ou ao código, cita pasta/data/session id e avisa que veio do indexador. A skill segue a mesma regra (busca quando você pede ou nesse fallback). `sync --embed` e `summarize --yes` manual continuam só com OK. O indexador também indexa as notas do vault (resultado `[note]`): como o Claude consulta o `_index.md` antes, um `[note]` significa nota que o índice não pegou. Regra (decidida em 2026-11-12): abrir a nota pelo path real, que é a fonte primária e está atual (o índice é cópia, só atualiza no sync), e oferecer melhorar as keywords da linha no `_index.md` via `/second-brain`. Ordem mais barata: vault primeiro (índice já no contexto + 1 `Read`), indexador depois (~1 a 1,5 s por busca com vetores, 0,05 s só BM25, e 2 a 3 chamadas).

## Como a busca funciona
- Cada sessão vira vários chunks (~1000 caracteres) com o texto do usuário e do assistente (sem saída de ferramentas nem thinking), mais um chunk de título/pasta e, se existir, um chunk com o resumo. A busca roda em todos eles: conteúdo inteiro e resumo.
- Full text (BM25, FTS5, sem acento/caixa): sempre ativo, sobre todos os chunks. Vetorial (fastembed): só sobre os chunks de título/índice e resumo, depois de `sync --embed` (o hook já faz); sem isso o `stats` mostra `com vetor: 0`. Com os dois, os rankings são fundidos por RRF (pesos iguais).
- **Vetores só de título/índice e resumo (desde a 0.3.0, 2026-11-12):** cada sessão tem ~2 chunks vetorizados (167 no total); o texto da conversa é só BM25. Modelo: MiniLM multilingual (0,22 GB). Busca com vetores leva ~1 s por causa do re-exec via `uv`.
- **Como decidi (10 perguntas de teste escritas por mim, top 3):** vetor sobre trechos crus da conversa: BM25 7/10, vetor 5/10, fusão RRF 6/10 (pior que só BM25). Vetor só de título+resumo: fusão 10/10, 1º lugar 6 a 8/10 contra 5/10 do BM25. Os 78 resumos do backlog foram feitos com claude-sonnet-5-5 (4 min 42 s, 4 em paralelo, 0 falhas). Modelo maior `mpnet` (1 GB) ficou pior (vetor sozinho 3/10, carga 5 a 10 s); `e5-large` (2,2 GB) foi cancelado (estimativa de 1h45 para embedar tudo) porque o ganho veio de mudar o que se vetoriza, não do modelo. Limite: só 10 perguntas, escolhidas por mim; vale revalidar com buscas reais suas.
- Os resumos sozinhos não melhoravam o vetor sobre trechos crus; o ganho só aparece quando o vetor olha o resumo e o título, que têm texto limpo e curto.
- O resultado é por sessão (melhor chunk) e traz título, resumo (se houver), id, comando de resume e um trecho. Fluxo para economizar tokens: `search` → `show <id> --summary` → `show <id>` só se servir.
- Resumo só existe para sessões já resumidas (hook SessionEnd daqui para frente, ou `summarize`) e para notas (linha do `_index.md`).

## Comandos (rodar no terminal)
```bash
S=~/Dropbox/claude_code/session-recall/skills/session-recall/session_recall.py
export SESSION_RECALL_NOTES_DIR=~/Dropbox/claude_code/second-brain   # só o Claude tem isso via settings.json; no terminal sem ela o sync ignora as notas (não apaga)

python3 $S sync                      # força um sync agora (incremental: só o que mudou)
python3 $S sync --full               # reindexa tudo ignorando o stamp; resumos ficam
python3 $S sync --embed              # gera vetores (fastembed via uv, 1ª vez é lenta)
python3 $S stats                     # docs por fonte, resumos, pendentes, chunks/vetores, último sync
python3 $S search "consulta" -n 10   # BM25 (+ vetores, RRF)
python3 $S show <prefixo-do-id> --summary   # só o resumo completo (ou avisa que não tem)
python3 $S show <prefixo-do-id> --max 0     # resumo + conversa inteira (padrão corta em 8000 caracteres)
python3 $S summarize --all           # só mostra o plano e o custo; com --yes executa
```
O `stats` mostra, por exemplo, `sessões sem resumo: 78` (backlog que o hook não cobre) e `chunks: 2671, com vetor: 0`. Não existe "reset": apagar o `index.db` perderia os resumos, que só vivem no índice; para refazer o índice use `sync --full`.
Modelos: resumo `claude-sonnet-5-5` ou `openrouter/deepseek/deepseek-v4.1-flash` (`SESSION_RECALL_SUMMARY_ENGINE` escolhe o motor, `SESSION_RECALL_SUMMARY_MODEL` o modelo); vetores `paraphrase-multilingual-MiniLM-L12-v2`, ~220 MB (`SESSION_RECALL_MODEL` troca). Primeiro `--embed` mediu ~6 min para ~2,6 mil chunks com um modelo pequeno.

Atalho: o menu do `claudinho` tem o item `indexador` (escolha entre `sync`, `sync --embed`, `summarize --all`, `summarize --all --yes` e `stats`), que já define `SESSION_RECALL_NOTES_DIR` e `SESSION_RECALL_SUMMARY_ENGINE=opencode`. Ver a nota claudinho.

## Depois de mexer no código
O hook e a skill do Claude usam a cópia em cache (`~/.claude/plugins/cache/session-recall/session-recall/<versão>/`), não o diretório-fonte; os comandos de terminal acima usam a fonte. Suba a `version` em `.claude-plugin/plugin.json` (sem isso o update não copia), rode `claude plugin update session-recall@session-recall` e reinicie a sessão (o hook só carrega no início). Versão atual: 0.3.2.

## Se algo falhar
- Hook não indexou: rode `sync` à mão e veja o erro. O hook descarta a saída (`>/dev/null`).
- Sessão não resumida: menos de 800 caracteres, ou o motor falhou (timeout de 300 s; modo opencode: quota/limite do modelo ou `opencode run` sem resposta). Rode `summarize <id> --yes`.
- Índice parece desatualizado: `sync` é incremental e barato.

## Links
- Pai: [[MOC-Areas]]
- Relacionadas: [[claudinho]], [[codeburn-referencia]]
