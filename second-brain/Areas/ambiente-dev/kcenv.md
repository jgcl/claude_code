---
title: kcenv — segredos de .env no Keychain do macOS
aliases: [kcenv, env no keychain, .env no keychain, migrar .env pro keychain, mover segredos pro keychain]
tags: [ssh, keychain, macos, segurança, script, dotenv]
status: active
created: 2026-11-13
updated: 2026-11-13
---
# kcenv — segredos de .env no Keychain do macOS

Script Python (só stdlib) que implementa a regra [[ssh-keychain]]: **nenhum segredo em texto puro, tudo no Keychain**. Ele lê um `.env`, deixa escolher as variáveis e move os valores pro Keychain, deixando a chave vazia no arquivo.

Arquivo: `~/Dropbox/claude_code/scripts/kcenv` · symlink: `~/.local/bin/kcenv`

## Comandos
```bash
kcenv import .env          # lista as variáveis e pede a seleção (Enter = pré-seleção)
kcenv import --yes .env    # move direto as prováveis secretas (teste/automação)
kcenv list .env            # mostra o que já está no Keychain (nunca mostra valor)
kcenv export .env          # imprime export KEY="valor" — use com eval
eval "$(kcenv export .env)"         # carrega no shell atual
kcenv run .env -- go run .          # roda o comando com os segredos injetados
kcenv add .env CHAVE                # valor lido do stdin (nunca do argv), grava e deixa CHAVE=
kcenv import .env --json            # candidatas em JSON (usado pelo claudinho)
kcenv import .env --only 1,3        # migra só as escolhidas, sem prompt
```

## No claudinho
Atalho `kcenv` na coluna Atalhos: submenu **criar env** (arquivo → nome → valor mascarado) e **migrar arquivo** (arquivo → lista com espaço marcando e `a` marcando tudo → aplica com `--only`). O valor nunca passa por argv: vai pelo stdin do `kcenv add`. Detalhes do menu na nota [[claudinho]].

## Arquivos de shell (`.zshrc`, `.zshenv`, `.bashrc`…)
Funciona igual: `kcenv import ~/.zshrc`. Lê linhas `export KEY=valor` **inclusive comentadas** (`#export`), ignora valor dinâmico (`$VAR`, `$(cmd)`, crase) e, ao migrar:
- troca o valor por vazio na linha (mantendo `export`/`#export`),
- acrescenta no fim do arquivo o bloco `eval "$(kcenv export ~/.zshrc 2>/dev/null)"`, que repõe os valores a cada novo shell,
- grava backup `.zshrc.kcenv-bak`.

Valor dinâmico (`PATH`, `NVM_DIR`) aparece como "dinâmico (ignorado)" no `kcenv list` e nunca é tocado.

## Como funciona
- Serviço no Keychain: `kcenv:<diretório absoluto do .env>`; conta: nome da variável. Dois `.env` de pastas diferentes não colidem.
- Leitura/escrita via `security find-generic-password` e `security -i` (o valor entra por stdin, **não** aparece em `ps`).
- Backend de detecção de segredo: nome contém `SECRET|TOKEN|PASSWORD|PASS|PRIVATE|CREDENTIAL|API_KEY|ACCESS_KEY|AUTH|DSN|CONN` ou valor é URL com `user:senha@`. É só pré-seleção: quem manda é a escolha no prompt.
- Depois do import: `.env` fica com `KEY=` vazio + backup completo em `.env.kcenv-bak` (apagar depois de conferir; adicionar ao `.gitignore`).
- `kcenv run` / `export` completam o que ficou vazio com o Keychain e mantêm os valores não migrados que ainda estão no `.env` (godotenv não sobrescreve env já definida, então o app continua funcionando).

## Limites (shortcut)
- Valores multi-linha e linhas sem `=` não são migrados.
- Não lê aspas internas nem interpolação de variável (parser simples de `KEY=valor`).
- Só reconhece `export KEY=valor` em arquivos de shell; `KEY=valor` sem `export` fica de fora.

## Quando o app quebra depois do import
O `.env` ficou com a chave vazia: o app tem que ser iniciado por `kcenv run .env -- <comando>` (ou com `eval "$(kcenv export .env)"` antes). Se algum daemon/serviço do sistema lê o `.env` sozinho, mantenha essa variável fora da migração (responda `none`/não selecione).

## Links
- Pai: [[MOC-Areas]]
- Relacionadas: [[ssh-keychain]]
