---
title: TV Samsung CU7700 43
aliases: [Samsung CU7700 43, TV Samsung, UN43CU7700GXZD]
tags: [rede-domestica, tizen, litefin, jellyfin]
status: active
created: 2026-12-16
updated: 2026-12-16
---
# TV Samsung CU7700 43

Dados confirmados pelo Apps2Samsung com a TV ligada em 2026-12-16.

| Campo | Valor |
|---|---|
| Nome na rede | Samsung CU7700 43 |
| Modelo | `UN43CU7700GXZD` |
| MAC | `F8:4E:58:B4:2A:E8` |
| IP observado na LAN | `192.168.31.219` |
| Sistema | Tizen 9.0 |
| Developer Mode | Ativo, com SDB na porta `26101` |
| Host PC IP | `192.168.31.5`, IP do Mac na data do teste |

Para reencontrar a TV, ligue-a e rode `apps2samsung-cli scan`. Confira o modelo e o MAC. O roteador também listava uma entrada genérica `TIZEN` em `192.168.31.116` com outro MAC.

Se o IP do Mac mudar, abra **Apps**, digite `12345`, atualize **Host PC IP** com o IPv4 atual do Mac e reinicie a TV. [Guia de Developer Mode do Apps2Samsung](https://github.com/Apps2Samsung/Apps2Samsung/wiki/FAQ#developer-mode)

## Litefin

O Apps2Samsung v3.3.1 instalou o Litefin `2.12.0` com o pacote `Litefin-2.12.0-Tizen-Modern.wgt`, adequado ao Tizen 9.0. A consulta `apps2samsung-cli installed --tv 192.168.31.219` confirmou o app `LitefinApp.Litefin` na TV. [Versão do Litefin](https://github.com/MoazSalem/litefin/releases/tag/v2.12.0)

A TV rejeitou o certificado Tizen Public com `[118, -12]` e `Invalid certificate chain with certificate in signature.` A instalação funcionou com o certificado Samsung Public criado após login no navegador. O Apps2Samsung guarda o certificado no Mac em `~/Library/Application Support/Apps2Samsung/Certificate`.

### Plugin de servidor no Jellyfin

O plugin Litefin `1.12.0.15` está ativo no Jellyfin `12.4.0` do MiniPC. A instalação manual usa `/Projects/media/jellyfin/config/plugins/Litefin/` no host, montado em `/config/plugins/Litefin/` no contêiner. O plugin aparece em **Painel → Plugins → Litefin** e dá suporte ao backup e à restauração das preferências do app. [Pacote oficial](https://github.com/MoazSalem/litefin-plugin/releases/tag/v1.12.0.15)

Na TV conectada à rede do Xiaomi, o endereço do Jellyfin é `http://192.168.31.147:8096`. Após o reinício, o log confirmou que o plugin carregou, e `/health` respondeu `200` tanto nesse endereço quanto em [jellyfin.joaogabriel.org](https://jellyfin.joaogabriel.org/).

## Links
- Pai: [[MOC-Areas]]
- Relacionadas: [[redmi-ax5400]], [[midia-minipc]]
