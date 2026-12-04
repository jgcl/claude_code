---
title: Chaves e tokens do SSH no Keychain do macOS
aliases: [token ssh no keychain, passphrase ssh no keychain, ssh-add keychain, UseKeychain]
tags: [ssh, keychain, macos, segurança, regra]
status: active
created: 2026-11-13
updated: 2026-11-13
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

## Se a senha voltar a ser pedida
1. `ssh-add -l` — chave sumiu do agente?
2. `security find-generic-password -s "<nome no Keychain>"` — item existe?
3. Recarregar: `ssh-add --apple-use-keychain ~/.ssh/id_ed25519`.
4. SSH dentro de apps gráficos (VS Code, GUI) pode usar outro contexto de Keychain: reabrir o app depois de adicionar a chave.

## Links
- Pai: [[MOC-Areas]]
