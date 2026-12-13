---
title: Chaves e tokens do SSH no Keychain do macOS
aliases: [token ssh no keychain, passphrase ssh no keychain, ssh-add keychain, UseKeychain]
tags: [ssh, keychain, macos, segurança, regra]
status: active
created: 2026-11-13
updated: 2026-12-13
---
# Chaves e tokens do SSH no Keychain do macOS

**Regra do dono (2026-11-13): todo token (passphrase de chave, token de agente, credencial de SSH) deve ficar no Keychain do macOS.** Nunca em arquivo em texto puro, nunca em variável exportada no shell, nunca digitada a cada uso.

## Chave com passphrase: guardar no Keychain
```bash
ssh-add --apple-use-keychain ~/.ssh/id_ed25519
```
Confere o que está carregado no agente:
```bash
ssh-add -l
```
(O `-K` é a forma antiga do `--apple-use-keychain`; o macOS atual aceita/normaliza.)

## `~/.ssh/config`: usar o Keychain automaticamente
```
Host *
  AddKeysToAgent yes
  UseKeychain yes
  IdentityFile ~/.ssh/id_ed25519
```
`UseKeychain yes` faz o macOS buscar a passphrase no Keychain em vez de pedir; `AddKeysToAgent yes` carrega a chave no agente ao usar.

## Tokens de SSH (ex.: chave de gateway, token de API de host)
- Guardar como item de senha genérico no Keychain (app Keychain Access ou `security add-generic-password`) e ler no script via `security find-generic-password -s <serviço> -w`.
- Se o serviço aceitar chave SSH em vez de token, preferir chave. Token é exceção.
- Nunca commitar, nunca colar em `.zshrc`/`.env` versionado, nunca em nota deste vault (aqui só se registra *onde* está, nunca o valor).

## Senha da conta `gabriel` no minipc

Para uso pelo Codex no Mac, cadastre a senha da conta Linux em um item genérico no chaveiro **login**, seguindo o cadastro do Redmi. Abra **Acesso às Chaves**, selecione **login** e pressione `⌘N`. Use `minipc-gabriel` como nome do item e `gabriel` como conta. Digite a senha diretamente na janela. Se o macOS pedir autorização para ler o item, aprove uma vez para a operação atual. [Controle de acesso do Keychain](https://support.apple.com/en-gb/guide/mac-help/kychn002/26/mac/26)

Pelo Terminal do Mac, rode o comando abaixo. `-w` no fim abre o prompt com entrada oculta e `-T ""` evita conceder acesso automático ao executável que cria o item. O cadastro usa o chaveiro padrão do Mac.

```bash
/usr/bin/security add-generic-password -a gabriel -s minipc-gabriel -T "" -w
```

Confira a existência do item pelo código de saída, com `0` indicando que foi encontrado.

```bash
/usr/bin/security find-generic-password -s minipc-gabriel -a gabriel >/dev/null
```

Use `ssh dev` com a chave SSH para conectar. Se a tarefa exigir `sudo`, passe a senha do Keychain diretamente para a entrada do `sudo` pela sessão SSH autenticada. O exemplo abaixo verifica a autenticação, se exigida pela política do minipc, sem executar um comando como root nem atualizar o cache do `sudo`. `StrictHostKeyChecking=yes` exige que a chave do host já seja conhecida. Use `-w` sempre dentro do pipe para manter a senha fora da saída do terminal, do chat e do histórico. [Manual do sudo](https://manpages.ubuntu.com/manpages/noble/man8/sudo.8.html)

```bash
(
  set -o pipefail
  /usr/bin/security find-generic-password -s minipc-gabriel -a gabriel -w |
    /usr/bin/ssh -T -o BatchMode=yes -o StrictHostKeyChecking=yes gabriel@dev \
      'sudo -S -k -v'
)
```

## Se a senha voltar a ser pedida
1. `ssh-add -l` — chave sumiu do agente?
2. `security find-generic-password -s "<nome no Keychain>"` — item existe?
3. Recarregar: `ssh-add --apple-use-keychain ~/.ssh/id_ed25519`.
4. SSH dentro de apps gráficos (VS Code, GUI) pode usar outro contexto de Keychain: reabrir o app depois de adicionar a chave.

## Links
- Pai: [[MOC-Areas]]
- Relacionadas: [[acesso-remoto-cloudflare]], [[kcenv]], [[redmi-ax5400]]
