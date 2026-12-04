---
title: opencode no Chrome (web e remoto)
aliases: [opencode serve, opencode pair, opencode web, opentunnel, opencode mobile]
tags: [opencode, web, remote, mobile]
status: active
created: 2026-11-12
updated: 2026-11-13
---
# opencode no Chrome (web e remoto)

Doc: https://opencode.ai/docs/cli/web/

## Acesso rápido
- `opencode pair`: imprime link + QR de uso único (expira em 5 min); abrir no Chrome loga com cookie de 30 dias. `opencode pair --remote` expõe pela internet via OpenTunnel (pede confirmação; sem TTY exige `--yes`).
- Pelo [[claudinho]]: atalho `opencode remoto` (2026-11-13) liga com `opencode pair --remote --yes` e desliga com `opencode service set remote false` + `opencode service start`. É por onde ativar sem derrubar a sessão aberta, porque ativar reinicia o servidor.
- `opencode service status`: mostra o endereço do serviço em background (macOS: `http://127.0.0.1:49374`).

## Servidor standalone (`opencode serve`)
- Usado em 2026-11-12: `OPENCODE_PASSWORD="<senha>" opencode serve --hostname 0.0.0.0 --port 4096`, aberto no Chrome em `http://<ip-do-mac>:4096`.
- **Login:** usuário é sempre `opencode`; só a senha muda. Sem a env, o `serve` gera senha aleatória nova a cada execução.
- Para fixar: `export OPENCODE_PASSWORD=...` no `~/.zshrc`. A senha escolhida não está no vault (é fraca e local).
- Parar: `pkill -f "opencode serve"`.

## Serviço em background
- `opencode service set password "<senha>"` fixa a senha do serviço (porta 49374), e vale só para ele, não para o `serve`. Depois `opencode service start`.
- **Armadilha:** `service set` reinicia o servidor; rodar de dentro de uma sessão do opencode a interrompe. Rodar num terminal à parte.
- Não existe opção documentada para desativar a senha (a UI web é sempre protegida).

## Acesso remoto pela internet (OpenTunnel)
- `opencode pair --remote` cria uma rota no [OpenTunnel](https://github.com/anomalyco/opentunnel) e imprime `https://<rota>.<id>.opentunnel.xyz` + QR. Testado em 2026-11-13: abre de qualquer rede, com cert válido (ZeroSSL/ACME), sem instalar CA em nada.
- É túnel TLS *blind*: o TLS termina na própria máquina (chave privada fica local) e o servidor deles só repassa bytes cifrados. O servidor segue escutando em `127.0.0.1:49374`; nenhuma porta do Mac é aberta.
- A rota é estável enquanto o remoto estiver ligado; a URL não aparece em logs públicos de certificado, mas **não é autenticação** — quem tiver URL + senha entra.
- **Armadilha:** o link/QR de pareamento é de **uso único e expira em 5 min**. O browser pode pré-carregar a URL e queimá-la sozinho. Se aparecer "This pairing link expired or was already used", rode `opencode pair --remote` de novo e abra/escaneie na hora (QR é mais confiável que copiar a URL).
- Depois do primeiro pareamento, o cookie do browser dura 30 dias e o app salva o perfil — não precisa gerar link novo até trocar a senha (o que desloga tudo).
- Desligar: `opencode service set remote false && opencode service start`.

## App no celular
- App oficial em https://opencode.ai/mobile (iOS via TestFlight beta, Android via Google Play). É um *remote*: as sessões continuam rodando no Mac.
- Conectado com sucesso em 2026-11-13 escaneando o QR de `opencode pair --remote`; depois disso o perfil fica salvo e é só abrir o app.
- Pelo que os docs oficiais mostram, o app oficial só aceita QR/link (+ Cloud Link pago). Para nunca mais gerar link, usar um cliente que aceite **host + senha manual** apontando para a URL do túnel (usuário `opencode` + a senha do serviço). Apps de terceiros fazem isso, mas alguns passam pelo relay deles — preferir o oficial ou a URL do próprio túnel.

## Segurança
- `--hostname 0.0.0.0` abre para a rede inteira e dá acesso a shell/arquivos do Mac: usar senha longa em rede compartilhada ou `--hostname 127.0.0.1`.
- A senha do serviço é o **único portão** quando exposto pela internet (o túnel dá shell/arquivos do Mac). Verificado 2026-11-13: senha do serviço com 32 caracteres (`opencode service set password "<senha>"`). O default gerado é literalmente `opencode` — nunca expor assim.
- `opencode service set password` reinicia o servidor: rodar em terminal à parte, nunca de dentro de uma sessão do opencode (derruba a própria sessão).

## Links
- Pai: [[MOC-Areas]]
- Relacionadas: [[claudinho]], [[opencode-le-claude-md]]
