---
title: claudinho, menu de atalhos no terminal
aliases: [claudinho, launcher, menu de atalhos]
tags: [claudinho, script, terminal, claude-code, agy, opencode, codeburn, cf-tunnel, python, curses]
status: active
created: 2026-11-12
updated: 2026-12-22
---
# claudinho

Script de terminal com tela de três colunas (sessões, pastas e atalhos), navegada com as setas. Basta digitar `claudinho`. Foi escrito primeiro em bash (menu numerado) e reescrito em Python com `curses` no mesmo dia, para ter setas e colunas sem gambiarra de escape ANSI.

## Onde fica e backup
- A fonte é `scripts/claudinho` no checkout de `claude_code`. No Linux, o checkout fica em `/Projects/claude_code`. No Mac, fica em `~/Dropbox/claude_code`.
- `~/.local/bin/claudinho` é um symlink para a fonte (`~/.local/bin` já está no PATH). Na raiz do checkout, recrie o symlink com `ln -sfn "$PWD/scripts/claudinho" ~/.local/bin/claudinho`.
- Carregue `scripts/claudinho.bash` no Bash ou `scripts/claudinho.zsh` no zsh. A função `claudinho` recebe a pasta selecionada após o menu encerrar e muda o diretório do shell atual com `cd`.
- O menu usa `python3` com `curses`, `sqlite3`, `unicodedata` e `urllib.parse` da biblioteca padrão. As ferramentas oferecidas em **Abrir em** dependem dos executáveis disponíveis no PATH.
- A seção de sessões tmux requer `tmux` instalado na máquina local.

## Tela e navegação
- Coluna esquerda: **Sessões**. No topo ficam as sessões existentes do tmux local. Abaixo, as 10 últimas de cada ferramenta (Claude Code, `agy`, `opencode` e Codex), juntas e ordenadas por data, com ferramenta, data, pasta e título.
- Coluna do meio (**Pastas**) mostra as pastas fixas existentes e as pastas de onde o claudinho foi iniciado nos últimos 5 dias.
- Coluna direita: **Atalhos**. `codeburn`, `kcenv`, `indexador`, `upgrade`, `cf-tunnel`, `opencode remoto`, `caffeinate`, `reload`, `sair`.
- Os atalhos `codeburn`, `kcenv`, `cf-tunnel` e `caffeinate` aparecem quando seus executáveis estão no PATH.
- Visual e telas pequenas: logo ASCII laranja (`#fab283`) centralizada no topo com assinatura `by João Laass`, paleta dark do `opencode` (`#fab283` / `#5c9cf5` / `#808080` / `#484848`, com fallback para atributos em terminais sem 256 cores). Abaixo de 20 linhas ou 52 colunas a logo some; se faltar largura, `fit()` descarta colunas da direita para a esquerda e os rodapés encurtam. O corte de texto (`clip`/`cellw` via `unicodedata`) respeita largura visual de 2 colunas (emoji/CJK) para não vazar sobre `│`.
- Setas cima e baixo navegam dentro da coluna (com wrap-around). Seta direita e esquerda trocam de coluna. `Enter` abre o item. Nas colunas **Pastas** e **Sessões**, `Espaço` abre diretamente com os padrões da ferramenta, usando OpenAI, GPT-6.2-Sol e `xhigh` para pastas e sessões do Codex (2026-12-22). `Esc` ou `q` fecha o claudinho na tela inicial.
- Depois das telas de escolha e dos programas abertos pelo menu, o claudinho volta ao menu inicial. Ao escolher `terminal` com a função Bash ou zsh carregada, o claudinho encerra e o shell atual entra na pasta escolhida. As listas de sessões são relidas a cada volta. Os `.jsonl` do Claude Code usam cache em memória por `(arquivo, mtime)` (`_CLAUDE_CACHE`) para não reler sessões grandes intocadas.
- Antes de abrir programas fora do curses (`codeburn`, `kcenv`, `indexador`, `upgrade`, `cf-tunnel`, `opencode remoto`), o claudinho limpa a tela restaurada por `endwin`. As telas de escolha e de status do `caffeinate` usam o próprio curses.
- Ao sair ele limpa a tela e o scrollback (2026-11-13): depois do `curses.wrapper`, imprime `ESC[H ESC[2J ESC[3J` no tty — a mesma sequência do `clear` do macOS —, pra não deixar o desenho dele no terminal. Vale ao sair por Esc, `q`, Ctrl-C ou pelo atalho `sair`. Sem tty (pipe ou `CLAUDINHO_DRY`) não imprime nada.
- Nas telas de escolha, seta esquerda ou Esc volta **um passo** (modo volta para effort, effort para modelo, modelo para o menu inicial). Ao voltar, a escolha anterior continua marcada. Submenus de passo único (`indexador`, `cf-tunnel`, `opencode remoto`, `caffeinate`) voltam direto ao menu inicial no Esc. Numa pasta, a pergunta "Abrir em" é o primeiro passo: Esc das etapas da ferramenta volta para ela (com a opção escolhida ainda marcada), e Esc dela vai ao menu inicial. **Só na tela inicial Esc e `q` fecham o claudinho**. `q` também volta nas telas de escolha, cancela o `caffeinate` e encerra a pausa depois de um comando. Em campos de texto, `q` é digitado normalmente.
- Ctrl-C fecha o claudinho nas telas do menu e quando mata um programa que ele abriu (`caffeinate`, `brew upgrade`, por sinal ou status 130). No `upgrade`, interrompe também o resto da sequência. `claude`, `agy`, `opencode` e `codeburn` tratam o Ctrl-C sozinhos. Depois que `terminal` abre, o próprio shell trata o Ctrl-C.

## Pastas
- As pastas fixas (`FOLDERS`) só aparecem se existirem. A pasta `projects` aponta para `/Projects` quando disponível e para `~/Downloads/projects` nos demais casos. `claude_code` aponta para o checkout do script. `financeiro2`, `bufunfa/backend` e `bufunfa/frontend` são caminhos relativos a `projects`.
- Espaço numa pasta inicia uma sessão nova do Codex com OpenAI, GPT-6.2-Sol e `xhigh`.
- Enter numa pasta abre **Abrir em**. A lista sempre oferece `terminal` e mostra apenas as ferramentas instaladas.
  - `terminal` encerra o menu e abre a pasta no shell.
  - `codex` abre uma sessão nova do Codex na pasta com as opções do assistente.
  - `claude code`: abre uma sessão nova do Claude Code na pasta (sem `--resume`), passando por modelo, effort e modo (`Sonnet 5.5`, `xhigh`, `yolo`).
  - `agy`: abre uma sessão nova do Antigravity CLI na pasta (sem `--conversation`), passando por `agy_wizard` (`Gemini 4 Carbon`, `high`, `yolo`).
  - `opencode`: abre uma sessão nova do opencode na pasta, perguntando só o modo (padrão `yolo` = `--auto`).
- **Fixas** (no topo da coluna): constante `FOLDERS` no topo do script; para incluir outra, some uma linha ali.
- **Pastas de início** (embaixo das fixas, adicionado em 2026-11-12): toda vez que o claudinho abre, registra a pasta de onde foi iniciado (`START`, o diretório atual) em `~/.local/state/claudinho-recent.json` (caminho real -> timestamp). A pasta fica na lista por **5 dias** (`TTL`) contando do último início nela: iniciar de novo renova o prazo. Ordem: a mais recente logo abaixo das fixas. O rótulo é o nome da pasta. Sai da lista quando vence, quando a pasta deixa de existir ou quando é igual a uma fixa (compara por caminho real). Arquivo local da máquina, fora do Dropbox; para limpar tudo, apague o arquivo. Se o arquivo estiver corrompido ou não gravável, o claudinho segue sem ele. No modo `CLAUDINHO_DRY` não grava. O `reload` não muda nada (mesma pasta, só renova o timestamp). O script não lê todas as subpastas de `~/Downloads/projects`.

## Atalhos
- `codeburn`: roda `codeburn report` (dashboard interativo).
- `kcenv` guarda segredos no Keychain do macOS ou no GNOME Keyring do Linux. Em **criar env**, `kcenv add` recebe o valor mascarado via stdin. Em **migrar arquivo**, `kcenv import <arquivo> --json` lista as variáveis. Espaço marca uma, `a` marca todas e Enter aplica a seleção via `--only`. Na entrada de texto, Enter confirma, Esc volta e Ctrl-U limpa. No Linux, **salvar env global** abre `scripts/salvar-env-global.py` para guardar a variável no chaveiro e registrar o nome em `~/.config/kcenv/global.env`. Veja a instalação na nota [[kcenv]].
- `indexador` oferece `sync` (padrão), `sync --embed` (gera vetores), `summarize --all` (mostra plano e custo), `summarize --all --yes` (resume as sessões sem resumo) e `stats`. Busca o script do session-recall e o vault no mesmo checkout do claudinho. Define `SESSION_RECALL_NOTES_DIR` para o vault e `SESSION_RECALL_SUMMARY_ENGINE=opencode` para resumir com `opencode run` via OpenRouter. Ao final, espera Esc, `q` ou Enter. Detalhes na nota [[session-recall]].
- `upgrade`: roda em sequência `brew upgrade`, `brew cleanup`, `claude upgrade`, `opencode upgrade` e `codex update`. O `agy` vem do cask `antigravity-cli`, gerenciado pelo `brew upgrade`, que desativa `agy update`. Se um falhar, segue para o próximo. No fim espera Esc, `q` ou Enter.
- `cf-tunnel` (2026-11-18): submenu do túnel nomeado Cloudflare que serve o `financeiro2` (`dinheiro.joaogabriel.org`), com **status** (padrão: container, estado na API e códigos HTTP de `/` e `/healthz`), **up** (ajusta ingress na porta 8080 e sobe o container Docker) e **down** (remove o container). Detalhes em [[tunel-cloudflare]].
- `opencode remoto` (2026-11-13): liga/desliga o acesso remoto do opencode pela internet. **ativar** roda `opencode pair --remote --yes` (OpenTunnel) e imprime o link de pareamento; **desativar** roda `opencode service set remote false` e `opencode service start`. Detalhes na nota [[opencode-web-chrome]].
- `caffeinate` roda `caffeinate <flag>` para o Mac não dormir, com **-ims** por padrão ou **-dims** para manter a tela acesa. O logo fica centralizado no topo da tela de status e se ajusta ao redimensionar o terminal. Esc cancela o comando e volta ao menu. Ctrl-C fecha o claudinho.
- `reload`: reinicia o claudinho (`os.execv`, relê o script e as listas).
- `sair`: fecha.

## Sessões
- **tmux local** (2026-12-04). A lista mostra apenas as sessões existentes desde 2026-12-22, com o título do painel ativo (`pane_title`), que o Codex usa para exibir o título da conversa. Se o painel estiver sem título ou mostrar só o hostname, a lista usa o nome da sessão tmux. Ao selecionar uma sessão, o Claudinho troca o cliente para ela se já estiver dentro do tmux e se conecta a ela se estiver fora.
  - **Encerrar uma sessão pelo menu do tmux.** Pressione `Ctrl+b`, depois `s`. Selecione a sessão com as setas, pressione `x` e confirme com `y`.
  - **Encerrar uma sessão pelo terminal.** Liste as sessões com `tmux ls`. Use `tmux kill-session -t '=NOME_DA_SESSAO'` com o nome exato que apareceu na lista do tmux.
  - **Encerrar todas as sessões.** `tmux kill-server` encerra o servidor, todas as sessões dele e os programas que rodam nelas.
- **Atalho rápido (`Espaço`)**. Retoma a sessão selecionada sem abrir o wizard, com OpenAI, GPT-6.2-Sol e `xhigh` no Codex, `Sonnet 5.5` + `xhigh` + `yolo` no `claude`, `Gemini 4 Carbon` + `high` + `yolo` no `agy` e `yolo` no `opencode`. `Enter` abre o wizard completo. Nas sessões tmux, ambas as teclas conectam à sessão existente.
- **codex**. `Enter` pergunta modelo e modo. `Espaço` retoma com `codex resume <id> --model gpt-6.2-sol -c 'model_provider="openai"' -c 'model_reasoning_effort="xhigh"'`, usando as permissões configuradas no Codex.
- **claude**: pergunta modelo (`Fable 5.2`, `Opus 5.5`, `Sonnet 5.5`, `Haiku 5.5`), effort (`low`, `medium`, `high`, `xhigh`, `max`) e modo. Pré-selecionados **Sonnet 5.5, xhigh e yolo**. Roda `claude --resume <id> --model <id completo> --effort --permission-mode` na pasta da sessão. Lista lida de `~/.claude/projects/*/*.jsonl` (com cache por `mtime`). Modos: `normal` = `manual`, `yolo` = `bypassPermissions`; `acceptEdits`, `plan` e `auto` usam o nome real.
- **agy** (2026-11-17): lê `conversation_summaries` em `~/.gemini/antigravity-cli/conversation_summaries.db` (exclui subagents: `parent_conversation_id = '' and nesting_depth = 0 and step_count > 0`). Em `agy_wizard`, escolhe família em `AGY_MODELS` (`Gemini 4 Carbon` padrão, `Gemini 4 Argon`, `Gemini 4 Hydrogen`, `Orchestrator (Carbon)`, `Orchestrator (Argon)`, `Gemini 3.8 Flash`, `Claude Sonnet 4.6`, `Claude Opus 4.6`, `GPT-OSS 120B`), pergunta `Effort` (`high` padrão) apenas quando o modelo tem variantes no `agy models`, e por fim `Modo` (`yolo` padrão = `--dangerously-skip-permissions`; `acceptEdits` = `--mode accept-edits`; `plan` e `auto` = `--mode <modo>`; `normal` sem flag). Retoma com `agy --conversation <id> --model <id>` na pasta extraída de `workspace_uris`.
- **opencode**: pergunta só o modo (padrão `yolo` = `--auto`), porque o TUI completo (`opencode`) não aceita `--model` nem `--agent`. A lista vem de `session_v2` em `~/.local/share/opencode/opencode.db` e retoma com `opencode -s <id>`.

## Testar
`CLAUDINHO_DRY=<arquivo>` grava os comandos no arquivo em vez de executar. A tela precisa de um terminal de verdade, então o teste em pty abre o claudinho e manda as setas em modo aplicação (`\x1bOA`, `\x1bOB`, `\x1bOC`, `\x1bOD`), `\r`, `" "` ou `\x1b`. A lógica de `wizard`, `agy_wizard` e `ask` também pode ser testada com uma tela falsa (`FakeScr`).
- **Armadilha do pty (2026-11-13):** o teste tem que drenar a saída o tempo todo (thread lendo o fd), senão o buffer do pty enche e o filho fica preso no `write` do ncurses.

Resultado esperado para uma sessão do Codex, com `Espaço`:
```
cd <pasta da sessão> && codex resume <id> --model gpt-6.2-sol -c 'model_provider="openai"' -c 'model_reasoning_effort="xhigh"'
```

Para uma sessão do Claude, com `Espaço` (ou três `Enter`):
```
cd <pasta da sessão> && claude --resume <id> --model claude-sonnet-5-5 --effort xhigh --permission-mode bypassPermissions
```

## Decisões e limites
- Python com `curses` em vez de bash: setas, colunas e redesenho em bash exigiriam tratar escapes e resize à mão.
- `MODELS` e `AGY_MODELS` guardam os IDs explícitos (estáticos, sem chamar `agy models` na abertura, que custaria ~2s de rede). Modelos de variante única no `agy` pulam a etapa `Effort`.
- Os programas do menu rodam como filhos. Quando chamado diretamente, `terminal` usa `exec` para substituir o processo do claudinho pelo shell de `$SHELL`, com `/bin/bash` como padrão. Nas funções Bash e zsh, o menu devolve o caminho em um arquivo temporário.
- Sair limpa a tela e o scrollback (`ESC[H ESC[2J ESC[3J`). Em `tmux`/`screen` antigo o `ESC[3J` pode não apagar o scrollback do multiplexador.
- Se o checkout mudar de lugar, atualize o symlink para a fonte.

## Links
- Pai: [[MOC-Areas]]
- Relacionadas: [[codeburn-referencia]], [[atualizar-python-go]], [[opencode-web-chrome]], [[kcenv]], [[session-recall]], [[tunel-cloudflare]], [[financeiro2]]
