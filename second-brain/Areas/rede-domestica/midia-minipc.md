---
title: Mídia no mini-PC
aliases: [mídia no MiniPC, perfis 4K, pilha de mídia]
tags: [rede-domestica, minipc, sonarr, radarr, prowlarr, qbittorrent, bazarr]
status: active
created: 2026-12-16
updated: 2026-12-19
---
# Mídia no mini-PC

A pilha roda no mini-PC `192.168.31.147`. O Compose e o README de operação ficam em `/Projects/media`, e as integrações usam a rede Docker `media-automation`. Na LAN, o Caddy atende os endereços HTTPS. O acesso externo passa pelo Cloudflare Access.

| Aplicação | Versão em 2026-12-16 | Interface |
| --- | --- | --- |
| Sonarr | `5.0.0.3119` beta (`develop`), imagem fixada por digest | [Sonarr](https://sonarr.joaogabriel.org/login) |
| Radarr | `7.0.3.10918` | [Radarr](https://radarr.joaogabriel.org/login) |
| Prowlarr | `3.1.0.5799` | [Prowlarr](https://prowlarr.joaogabriel.org/login) |
| Bazarr | `1.6.3` | [Bazarr](https://bazarr.joaogabriel.org/login) |

## Perfis 4K

Cada aplicativo tem um perfil chamado **4K** em **Settings → Profiles**. Ambos aceitam exclusivamente WEBRip-2160p, WEBDL-2160p e Blu-ray 2160p.

| Aplicação | Base | Upgrades |
| --- | --- | --- |
| Sonarr | `WEB-2160p` do TRaSH | Desativados |
| Radarr | `UHD Bluray + WEB` | Ativados, com idioma original |

## Downloads e indexadores

O cliente aponta para `http://qbittorrent:8082` na rede Docker. Os downloads ficam em `/Projects/media/data/downloads` no host, montado em `/media/downloads` nos contêineres. Downloads incompletos ficam em `/media/downloads/incompletos`.

| Aplicação | Categoria do qBittorrent | Downloads | Biblioteca |
| --- | --- | --- | --- |
| Sonarr | `series` | `/media/downloads/series` | `/media/series` |
| Radarr | `filmes` | `/media/downloads/filmes` | `/media/filmes` |

O Prowlarr faz a sincronização completa dos indexadores com Sonarr e Radarr. O TorrentLeech foi validado com a conta já configurada no Prowlarr do mini-PC. The Pirate Bay e TorrentDownload passaram nos testes e ficaram ativos.

1337x e Uindex estão desativados por bloqueio de acesso. EBookBay está desativado por falha na validação TLS. BitRu, BitSearch e Torrent[CORE] estavam sem definição na versão instalada. Telegram e FlareSolverr ficaram fora da migração.

## Seed do qBittorrent e ratio no TorrentLeech

Em 2026-12-19, o qBittorrent v5.3.1 rodava com UID e GID `1000`. Todos os arquivos de download estavam legíveis pelo processo, e os quatro arquivos completos correspondiam aos tamanhos informados pelos torrents. Sonarr e Radarr preservavam os downloads completos para seed.

A porta de peers `6881` foi inicialmente publicada e depois substituída, no mesmo dia, pela porta fixa `51413` TCP/UDP em `192.168.31.147`. O Compose define `TORRENTING_PORT=51413`, e a API confirmou a porta de escuta com a seleção aleatória desabilitada. O Redmi encaminha a porta para o mini-PC e a Vivo encaminha para a WAN do Redmi. As regras anteriores de 6881 foram removidas dos dois roteadores. O teste externo confirmou a abertura TCP de 51413 após configurar e renovar as regras. A configuração UDP foi confirmada no Docker e nos dois roteadores. O acesso UDP externo e o encaminhamento pela Goin ainda precisam de teste.

O script `/Projects/media/ops/seed_port.py` verifica e restaura os encaminhamentos. O cron de `gabriel` executa a cada 15 minutos, após o boot e, com `--renew`, às 00h07 e 12h07 para renovar a concessão da Vivo. Veja a seção UPnP da nota [[roteadores]] e o README de `/Projects/media`.

Na verificação, havia quatro torrents completos do TorrentLeech, três disponíveis para seed sem leechers conectados e um na fila. O upload acumulado era zero. Os trackers dos três torrents ativos informavam zero leechers. O qBittorrent já estava sem limite de velocidade de upload, ratio ou tempo de seed.

### Ajustes recomendados (ainda não aplicados)

Em **Settings → BitTorrent → Torrent Queueing**, aumentar o máximo de uploads ativos de 3 para 20 e o máximo de torrents ativos de 5 para 23. Manter três downloads simultâneos.

Para melhorar o ratio, priorizar torrents recentes identificados como Freeleech, com muitos leechers em relação ao número de seeders, e manter os arquivos disponíveis continuamente. Conferir os requisitos de seed da classe da conta no TorrentLeech antes de remover um torrent.

O timer `media-disk-guard.timer` pausa downloads incompletos quando o disco chega a 78% e permite retomada abaixo de 75%. Torrents completos continuam em seed. Com o disco a 73% na verificação, a recomendação foi começar com um torrent de 3 a 5 GB.

## Legendas PT-BR no Bazarr

O perfil **Português (Brasil)** é o padrão de filmes e séries. O Bazarr consulta Sonarr e Radarr por `sonarr:8989` e `radarr:7878` na rede `media-automation`. Ele busca legendas completas em PT-BR com SubF2M, YIFY Subtitles e TVsubtitles. Salva as legendas em UTF-8 junto ao vídeo e ajusta o sincronismo pelo áudio quando o resultado tem pontuação mais baixa. A verificação detectou PT-BR no filme já sincronizado com o Radarr.

O painel do MiniPC verifica `/api/system/ping` e oferece o link do Bazarr. O domínio tem HTTPS local pelo Caddy e acesso externo no túnel `media`, com a mesma política do Cloudflare Access do Sonarr. O usuário do Bazarr é `gabriel` e a senha está no Keychain do Mac como `BAZARR_PASSWORD`, no grupo `~/.config/kcenv/bazarr/.env`. A integração e o perfil persistem em `/Projects/media/bazarr/config/`.

No Mac, copie a senha do Keychain para a área de transferência.

```bash
/usr/bin/security find-generic-password \
  -s "kcenv:$HOME/.config/kcenv/bazarr" \
  -a BAZARR_PASSWORD -w | /usr/bin/pbcopy
```

## Migração de 2026-12-16

A configuração veio da instância DigitalOcean. Foram migrados 8 perfis e 57 formatos personalizados para o Sonarr, e 7 perfis e 53 formatos para o Radarr, além dos limites de qualidade e ajustes de mídia aplicáveis. Os perfis **4K** foram criados depois da migração.

A validação confirmou os perfis via HTTPS na LAN, a conexão com o qBittorrent, a sincronização do Prowlarr e a saúde dos três serviços. Os backups pré-migração estão em `/home/gabriel/.local/state/media-config-backups/20261216-210221`. O subdiretório `sonarr-pre-v5` guarda o banco, o `config.xml` e o Compose anteriores à atualização do Sonarr. [Release LinuxServer](https://github.com/linuxserver/docker-sonarr/releases/tag/develop-5.0.0.3119-ls216)

## Links

- Pai: [[MOC-Areas]]
- Relacionadas: [[acesso-remoto-cloudflare]], [[roteadores]], [[ssh-keychain]]
