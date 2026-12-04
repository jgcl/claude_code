---
title: kcenv — segredos de .env no Keychain e no chaveiro do Linux
aliases: [kcenv, env no keychain, .env no keychain, migrar .env pro keychain, mover segredos pro keychain, kcenv no Linux, GNOME Keyring]
tags: [ssh, keychain, macos, linux, segurança, script, dotenv]
status: active
created: 2026-11-13
updated: 2026-12-04
---
# kcenv — segredos de .env no Keychain e no chaveiro do Linux

Script Python (só stdlib) que move os valores selecionados do `.env` pro chaveiro e deixa as chaves vazias no arquivo. Usa o Keychain no macOS e o Secret Service no Linux.

Arquivo `scripts/kcenv` no checkout de `claude_code`, acessível pelo symlink `~/.local/bin/kcenv`.

## Linux Mint

```bash
sudo apt install libsecret-tools
mkdir -p ~/.local/bin
ln -s /Projects/claude_code/scripts/kcenv ~/.local/bin/kcenv
```

O GNOME Keyring oferece o Secret Service da sessão gráfica. Se pedir, desbloqueie o chaveiro **Login** em **Senhas e Chaves** (`seahorse`). O `~/.local/bin` precisa estar no `PATH` para o `claudinho` encontrar o `kcenv`.

Para a Cloudflare, use **Atalhos → kcenv → criar env**, escolha o `.env` e cadastre `CLOUDFLARE_API_TOKEN`. Rode o programa com `kcenv run .env -- <comando>`. O `secret-tool` usa os atributos `service` e `account` descritos abaixo para recuperar o item.

### Token global da Cloudflare por SSH

No Linux Mint, `~/.config/kcenv/global.env` (permissão `0600`) contém a linha `CLOUDFLARE_API_TOKEN=`. O valor fica no GNOME Keyring. Rode o script local em `/Projects` para cadastrar ou atualizar o token de qualquer pasta.

```bash
/Projects/salvar-token-cloudflare.py
kcenv list "$HOME/.config/kcenv/global.env"
kcenv run "$HOME/.config/kcenv/global.env" -- <comando>
```

Em uma sessão SSH sem interface gráfica, `kcenv: falha ao gravar no Secret Service da sessão` pode indicar que o chaveiro **Login** está bloqueado e que o GNOME falhou ao abrir o prompt gráfico. Nesse caso, o script pede a senha do chaveiro no terminal e desbloqueia o serviço que já está rodando. Depois pede o token e o envia para `kcenv add` pelo stdin. Os dois prompts são mascarados.

O script usa `/usr/bin/python3` com PyGObject e o typelib `Secret` do Linux Mint. O desbloqueio usa a API D-Bus privada `UnlockWithMasterPassword` do GNOME Keyring. O fluxo por SSH foi testado com um chaveiro isolado e um token fictício.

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
- O serviço é `kcenv:<diretório absoluto do .env>` e a conta é o nome da variável. Arquivos em diretórios distintos ficam em serviços distintos.
- O macOS usa `security find-generic-password` e `security -i`. O Linux usa `secret-tool lookup` e `secret-tool store`. Na gravação, o valor entra por stdin e fica fora dos argumentos de processo.
- Backend de detecção de segredo: nome contém `SECRET|TOKEN|PASSWORD|PASS|PRIVATE|CREDENTIAL|API_KEY|ACCESS_KEY|AUTH|DSN|CONN` ou valor é URL com `user:senha@`. É só pré-seleção: quem manda é a escolha no prompt.
- Depois do import, o `.env` fica com `KEY=` vazio. O `.env.kcenv-bak` mantém os valores originais em texto puro com permissão `0600`. Exclua o backup depois de conferir a migração e adicione o padrão `*.kcenv-bak` ao `.gitignore`.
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
