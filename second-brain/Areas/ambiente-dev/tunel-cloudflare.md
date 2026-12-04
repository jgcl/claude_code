---
title: Túnel Cloudflare (quick e nomeado)
aliases: [cloudflared, quick tunnel, trycloudflare, túnel cloudflare, expor app local, túnel nomeado, cf-tunnel]
tags: [tunel, cloudflare, docker, dev]
status: active
created: 2026-11-14
updated: 2026-11-17
---
# Túnel Cloudflare (quick e nomeado)

Expor um app local (ex.: servidor Go em `:8080`) pra internet e abrir no celular, sem configurar DNS/domínio. Testado em 2026-11-14 com o app do [[financeiro]].

## Quick tunnel (sem conta)
Uma linha, via Docker; imprime uma URL aleatória `https://<palavras>.trycloudflare.com`:

```
docker run -d --name cf-financeiro cloudflare/cloudflared:latest \
  tunnel --url http://host.docker.internal:8080
```

- A URL sai nos logs: `docker logs cf-financeiro` (procure por `trycloudflare.com`).
- `host.docker.internal` aponta do container pro Mac (funciona no OrbStack). O app precisa escutar em todas as interfaces (`:8080`, não `127.0.0.1`).
- A URL **muda a cada subida** e **não tem autenticação**.
- Parar: `docker rm -f cf-financeiro`.

## Túnel nomeado (URL fixa)
Com conta Cloudflare e o **tunnel token** (no Keychain/[[kcenv]], nunca no vault). Dá URL estável no seu domínio, mas continua **sem login** — a proteção tem que ser do app, não do túnel.

Conferido em 2026-11-17 servindo o [[financeiro2]] em `https://dinheiro.joaogabriel.org` (porta 5173 do Vite, que faz proxy de `/api`).

Três peças, todas via API (só precisa de `CLOUDFLARE_API_TOKEN` + `CLOUDFLARE_ACCOUNT_ID`):

1. **Ingress** do túnel (`PUT /accounts/{acc}/cfd_tunnel/{id}/configurations`) — o `cloudflared` rodando com token lê a config remota:
   ```json
   {"config":{"ingress":[{"hostname":"dinheiro.joaogabriel.org","service":"http://host.docker.internal:5173"},{"service":"http_status:404"}]}}
   ```
2. **DNS**: CNAME `dinheiro` → `<tunnel-id>.cfargotunnel.com`, proxied (TTL 1).
3. **Token de execução**: `GET /accounts/{acc}/cfd_tunnel/{id}/token` (resposta é objeto com `.result`; em chamadas antigas veio string) e `docker run -e TUNNEL_TOKEN=... cloudflare/cloudflared:latest tunnel --no-autoupdate run`.

Detalhes que pegam:
- A Cloudflare publica a hostname em **443 e 80 automaticamente** — não se configura porta; o `docker run` não abre porta nenhuma (é saída QUIC).
- `service` com `localhost` aponta pro *container*; use `host.docker.internal:PORT` (+ `--add-host host.docker.internal:host-gateway`).
- App atrás do túnel precisa escutar em todas as interfaces (`:5173`, `host: true` no Vite) e `allowedHosts: true`.
- Túnel parado/container removido com a config ainda ativa → **502** na hora.
- `GET /cfd_tunnel/{id}/token` devolve JSON **objeto** `{"result": "<token base64>"}`; passar o objeto inteiro como `TUNNEL_TOKEN` faz o cloudflared dizer *"Provided Tunnel token is not valid"*.
- Token da API não lê `GET /accounts/{id}` (9109) mesmo funcionando em DNS/túnel — é falta do escopo *Account Settings:Read*, não ID errado.
- `APP_BASE_URL`/`FRONTEND_URL` do app têm que ser a URL pública: senão o `redirect_uri` do Google sai como `localhost` e o cookie não sai `Secure`.

## Script: `cf-tunnel`
`~/Dropbox/claude_code/scripts/cf-tunnel` (symlink em `~/.local/bin`): lê as credenciais do ambiente ou do Keychain (`kcenv:$HOME`), resolve o túnel `mac` pelo nome, ajusta o ingress e sobe o container.

```
cf-tunnel up [porta]   # default 5173; PUT de ingress só se a porta mudou
cf-tunnel down
cf-tunnel status       # container + status na API + teste https://<host>/ e /healthz
```

Trocar de app/host: `DOMAIN=outro.exemplo TUNNEL=mac PORT=8080 cf-tunnel up 8080`.

## Segurança
- Sem login no app, o link é **aberto**: quem tiver a URL vê os dados. Usar só pra validação e derrubar depois.
- Se o app cair, o link responde **502**.
- Caminho parecido pro opencode remoto (com senha): [[opencode-web-chrome]] (OpenTunnel).

## Links
- Pai: [[MOC-Areas]]
- Relacionadas: [[opencode-web-chrome]], [[kcenv]], [[financeiro2]], [[financeiro]]
