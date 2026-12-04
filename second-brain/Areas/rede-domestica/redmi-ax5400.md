---
title: Redmi AX5400 e reservas DHCP
aliases: [Redmi Gaming Router AX5400, API Redmi AX5400, reserva DHCP Redmi]
tags: [rede-domestica, roteador, dhcp, api]
status: active
created: 2026-12-04
updated: 2026-12-04
---
# Redmi AX5400 e reservas DHCP

Redmi AX5400 para jogos, versão chinesa. Painel local em `http://192.168.31.1/`, rede `192.168.31.0/24`. O painel identificou o modelo `RB04` e o firmware `1.0.95`.

## Reservas aplicadas em 2026-12-04

| Dispositivo | Interface | MAC | IP reservado |
|---|---|---|---|
| `gabriel-ALLOY9-7940HS` | Wi-Fi | `54:E4:ED:75:4A:86` | `192.168.31.153` |
| `gabriel-ALLOY9-7940HS` | Ethernet | `58:47:CA:7E:34:D9` | `192.168.31.147` |

As duas interfaces já usavam esses IPs. O roteador identificou a conexão por cabo como `type=line`. Cada inclusão retornou `code=0`, e a consulta final a `macbind_info` confirmou as duas reservas em `list`.

## API local do painel

As rotas abaixo começam em `http://192.168.31.1/cgi-bin/luci`. As rotas autenticadas usam `/;stok=<token>` antes de `/api`. Uma consulta sem token retornou `code=401`, com a mensagem `Invalid token`.

| Método e rota | Uso |
|---|---|
| `GET /web` | Abre o painel e fornece os parâmetros do desafio de login. |
| `GET /api/xqsystem/init_info` | Informa o modo de autenticação. Neste firmware, `newEncryptMode=1` selecionou SHA-256. |
| `POST /api/xqsystem/login` | Recebe `username=admin`, `logtype=2`, `nonce` e a resposta ao desafio no campo `password`. Retorna o token de sessão. |
| `GET /;stok=<token>/api/misystem/devicelist` | Lista os dispositivos e permite conferir hostname, MAC e IP atual. |
| `GET /;stok=<token>/api/xqnetwork/lan_dhcp` | Consulta o estado e a faixa de endereços do DHCP. |
| `POST /;stok=<token>/api/xqnetwork/mac_bind` | Cria a reserva. Envia o campo `data` como JSON serializado em formulário URL-encoded. |
| `GET /;stok=<token>/api/xqnetwork/macbind_info` | Consulta as reservas aplicadas em `list` e os clientes em `devicelist`. |

O login seguiu o desafio do painel. O nonce tem o formato `0_<deviceId>_<timestamp_unix_em_segundos>_<aleatório>`. No modo SHA-256, o campo `password` recebe `sha256(nonce + sha256(senha + key).hexdigest()).hexdigest()`, com `deviceId` e `key` fornecidos pela página. A senha fica no Keychain do macOS, no item `redmi-ax5400`, conta `admin`.

Exemplo do campo `data` enviado para a reserva Wi-Fi.

```json
[{"ip":"192.168.31.153","mac":"54:E4:ED:75:4A:86","name":"gabriel-ALLOY9-7940HS"}]
```

No painel chinês, a seção fica em **常用设置 → 局域网设置 → DHCP静态IP分配**. [Guia da Xiaomi](https://ics-resources.xiaomi.com/ics-resources/articles/609618d3bd1797fb3ecb873c.html)

## Links
- Pai: [[MOC-Areas]]
