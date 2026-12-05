---
title: Roteadores da rede doméstica
aliases: [roteadores, modem da Vivo, modem da Goin, cofres dos roteadores]
tags: [rede-domestica, roteador, kcenv, dual-wan]
status: active
created: 2026-12-04
updated: 2026-12-04
---
# Roteadores da rede doméstica

O Redmi recebe as duas WANs por cabo, uma do roteador da Vivo e outra do roteador da Goin. Os dois roteadores das operadoras mantêm seus próprios Wi-Fi. O plano para cobrir reinícios do Redmi é manter o mini-PC ligado a ele por cabo e usar o Wi-Fi da Goin como reserva.

| Entrada no `kcenv` | Equipamento | Firmware | Hardware | Painel local |
|---|---|---|---|---|
| `xiaomi` | Xiaomi Redmi AX5400, versão chinesa | MiWiFi estável `1.0.95` | `RB04` | `http://192.168.31.1/` |
| `vivo` | Askey RTF8115VW | `BR_SG_g14.17_RTF_TEF001_V9.21_V023` | `REV5` | `http://192.168.15.1/` |
| `goin` | FiberHome HG6245D, GPON | `RP2661` | `WKE2.094.277A01` | `http://192.168.1.1/` |

Em 2026-12-04, os três painéis aceitaram login com as credenciais cadastradas pelo `kcenv` no Mac. O Redmi aceitou o login por HTTPS. Na Vivo e na Goin, o teste usou HTTP local.

## Credenciais no chaveiro

Rode `~/Dropbox/claude_code/scripts/salvar-roteador.py` no terminal e selecione o roteador. Escolha **1 (Modem)** para informar IP, usuário e senha do painel ou **2 (Wi-Fi)** para informar o nome da rede (SSID) e a senha. O script recebe esses dados com entrada oculta. Cada cadastro fica no chaveiro da máquina que executou o script, no Keychain no Mac ou no GNOME Keyring no Linux Mint.

| Entrada | Modem | Wi-Fi |
|---|---|---|
| `xiaomi` | `~/.config/kcenv/roteadores/xiaomi/.env` | `~/.config/kcenv/roteadores/xiaomi/wifi.env` |
| `vivo` | `~/.config/kcenv/roteadores/vivo/.env` | `~/.config/kcenv/roteadores/vivo/wifi.env` |
| `goin` | `~/.config/kcenv/roteadores/goin/.env` | `~/.config/kcenv/roteadores/goin/wifi.env` |

Cada arquivo contém só o nome da variável e `=`. Use `kcenv run <arquivo.env> -- <comando>` para carregar o JSON no ambiente do comando. O `.env` do modem carrega `ROTEADOR_CREDENCIAIS` com `ip`, `usuario` e `senha`. O `wifi.env` carrega `ROTEADOR_WIFI_CREDENCIAIS` com `ssid` e `senha`. Para conferir se o item existe no chaveiro, use `kcenv list` com o caminho do arquivo.

## Links
- Pai: [[MOC-Areas]]
- Relacionadas: [[redmi-ax5400]], [[kcenv]]
