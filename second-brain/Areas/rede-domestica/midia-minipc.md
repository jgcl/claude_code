---
title: Mídia no mini-PC
aliases: [mídia no MiniPC, perfis 4K, pilha de mídia]
tags: [rede-domestica, minipc, sonarr, radarr, prowlarr, qbittorrent, bazarr]
status: active
created: 2026-12-16
updated: 2026-12-16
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
