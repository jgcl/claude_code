---
title: Mídia no mini-PC
aliases: [mídia no MiniPC, perfis 4K, pilha de mídia]
tags: [rede-domestica, minipc, sonarr, radarr, prowlarr, qbittorrent, bazarr, autobrr, torrentleech]
status: active
created: 2026-12-16
updated: 2026-12-21
---
# Mídia no mini-PC

A pilha roda no mini-PC `192.168.31.147`. O Compose e o README de operação ficam em `/Projects/media`, e as integrações usam a rede Docker `media-automation`. Na LAN, o Caddy atende os endereços HTTPS. As interfaces publicadas externamente usam o túnel de mídia, com autenticação conforme o serviço. O Autobrr tem acesso HTTPS pela LAN.

| Aplicação | Versão verificada | Interface |
| --- | --- | --- |
| Sonarr | `5.0.0.3119` beta (`develop`), imagem fixada por digest (16/12) | [Sonarr](https://sonarr.joaogabriel.org/login) |
| Radarr | `7.0.3.10918` (16/12) | [Radarr](https://radarr.joaogabriel.org/login) |
| Prowlarr | `3.1.0.5799` (16/12) | [Prowlarr](https://prowlarr.joaogabriel.org/login) |
| Bazarr | `1.6.3` (16/12) | [Bazarr](https://bazarr.joaogabriel.org/login) |
| qBittorrent | `5.3.1` (21/12) | [qBittorrent](https://qbittorrent.joaogabriel.org/) |
| Autobrr | `v1.93.0` (21/12), imagem fixada por digest | [Autobrr HTTPS local](https://autobrr.home.joaogabriel.org/) |

## Perfis 4K

Cada aplicativo tem um perfil chamado **4K** em **Settings → Profiles**. Ambos aceitam exclusivamente WEBRip-2160p, WEBDL-2160p e Blu-ray 2160p.

| Aplicação | Base | Upgrades |
| --- | --- | --- |
| Sonarr | `WEB-2160p` do TRaSH | Desativados |
| Radarr | `UHD Bluray + WEB` | Ativados, com idioma original |

## Downloads e indexadores

O cliente aponta para `http://qbittorrent:8082` na rede Docker. Os downloads ficam em `/Projects/media/data/downloads` no host, montado em `/media/downloads` nos contêineres. Downloads incompletos ficam em `/media/downloads/incompletos`.

Em 21/12/2026, toda a árvore `/Projects/media/data` foi migrada para a partição Ext4 dedicada `/dev/nvme0n1p1` (683,7 GB brutos). O sistema de arquivos tinha 539 GiB livres após a cópia dos 82 GiB de mídia. Os quatro torrents completos e os quatro grupos de hardlinks foram preservados. O qBittorrent confirmou os trackers e o seed depois da reinicialização e da remoção da cópia antiga. A montagem por UUID é obrigatória antes do Docker. Detalhes em [[armazenamento-minipc]].

| Aplicação | Categoria do qBittorrent | Downloads | Biblioteca |
| --- | --- | --- | --- |
| Sonarr | `series` | `/media/downloads/series` | `/media/series` |
| Radarr | `filmes` | `/media/downloads/filmes` | `/media/filmes` |
| Autobrr | `autobrr` | `/media/downloads/autobrr` | — |

O Prowlarr faz a sincronização completa dos indexadores com Sonarr e Radarr. Em 2026-12-21, o login do TorrentLeech no Prowlarr foi corrigido para o nickname `jgcl88`, pois a autenticação direta com o e-mail foi rejeitada. A senha existente foi preservada e o teste do indexador após a alteração retornou HTTP 200. The Pirate Bay e TorrentDownload passaram nos testes da migração e ficaram ativos.

1337x e Uindex estão desativados por bloqueio de acesso. EBookBay está desativado por falha na validação TLS. BitRu, BitSearch e Torrent[CORE] estavam sem definição na versão instalada. Telegram e FlareSolverr ficaram fora da migração.

## Seed do qBittorrent e ratio no TorrentLeech

Em 2026-12-19, o qBittorrent v5.3.1 rodava com UID e GID `1000`. Todos os arquivos de download estavam legíveis pelo processo, e os quatro arquivos completos correspondiam aos tamanhos informados pelos torrents. Sonarr e Radarr preservavam os downloads completos para seed.

A porta de peers `6881` foi inicialmente publicada e depois substituída, no mesmo dia, pela porta fixa `51413` TCP/UDP em `192.168.31.147`. O Compose define `TORRENTING_PORT=51413`, e a API confirmou a porta de escuta com a seleção aleatória desabilitada. O Redmi encaminha a porta para o mini-PC e a Vivo encaminha para a WAN do Redmi. As regras anteriores de 6881 foram removidas dos dois roteadores. O teste externo confirmou a abertura TCP de 51413 após configurar e renovar as regras. A configuração UDP foi confirmada no Docker e nos dois roteadores. O acesso UDP externo e o encaminhamento pela Goin ainda precisam de teste.

O script `/Projects/media/ops/seed_port.py` verifica e restaura os encaminhamentos. O cron de `gabriel` executa a cada 15 minutos, após o boot e, com `--renew`, às 00h07 e 12h07 para renovar a concessão da Vivo. Veja a seção UPnP da nota [[roteadores]] e o README de `/Projects/media`.

Na verificação, havia quatro torrents completos do TorrentLeech, três disponíveis para seed sem leechers conectados e um na fila. O upload acumulado era zero. Os trackers dos três torrents ativos informavam zero leechers. O qBittorrent já estava sem limite de velocidade de upload, ratio ou tempo de seed.

### Ajustes aplicados em 2026-12-21

Em **Settings → BitTorrent → Torrent Queueing**, a fila ficou habilitada com 10 uploads, 3 downloads e 13 torrents ativos simultaneamente (`max_active_uploads=10`, `max_active_downloads=3`, `max_active_torrents=13`). O início forçado (`[F] Seeding`) e o Super Seeding foram desativados. Os cinco torrents completos ficaram disponíveis para seed normal, com upload sem limite de velocidade, ratio ou tempo de seed.

Um torrent de The Simpsons recém-adicionado manualmente ficou em `missingFiles` após a rejeição dos dados de retomada por divergência no tamanho de um arquivo. A rechecagem forçada (`Force recheck`) resolveu o erro, o tracker passou a funcionar e o download atingiu 100%. O tracker alternativo pode permanecer em “Não contactado ainda” enquanto o principal do mesmo nível funciona. A porta TCP 51413 foi novamente validada externamente.

DHT, PeX e LSD permanecem habilitados globalmente para torrents públicos. O qBittorrent desativa a descoberta de peers por esses mecanismos nos torrents marcados como privados, como os do TorrentLeech. O [wiki do TorrentLeech](https://wiki.torrentleech.org/doku.php/qbit_dht) orienta a desativação global.

O timer `media-disk-guard.timer` verifica o espaço livre a cada segundo em `/Projects/media/data/downloads`, na partição dedicada de mídia. Em 21/12/2026, Gabriel esclareceu que a reserva de **300 GB livres** do Autobrr se destina aos seus outros downloads. Como a partição é exclusiva para mídia, Gabriel definiu o limite global de 150 MB livres. A configuração em `/etc/media-disk-guard/settings` usa `PAUSE_FREE_GB=0.15` e `RESUME_FREE_GB=1`: pausa downloads incompletos quando há 150 MB livres ou menos (150.000.000 bytes), retomando os downloads pausados pela proteção quando há mais de 1 GB livre. O timer usa `OnUnitInactiveSec=1s` e `AccuracySec=100ms`, e a unidade usa `StartLimitIntervalSec=0` para permitir as execuções periódicas. Os limites fracionários e a execução contínua do serviço foram testados. Torrents completos continuam em seed. O modo anterior por percentual (`PAUSE_AT=78`, `RESUME_BELOW=75`) segue disponível caso os limites absolutos sejam retirados.

### Links do TorrentLeech

| Recurso | Endereço |
| --- | --- |
| Site e login | [torrentleech.org](https://www.torrentleech.org/) |
| Wiki, FAQ e dúvidas | [Wiki oficial](https://wiki.torrentleech.org/doku.php) |
| Suporte ao vivo | [Chat de suporte](https://www.torrentleech.org/user/chat/guest) |
| Fórum | [Fórum do TorrentLeech](https://forums.torrentleech.org/) |
| Perfil e chave RSS | [Editar perfil de jgcl88](https://www.torrentleech.org/profile/jgcl88/edit) |
| RSS dos 100 lançamentos mais recentes | `https://rss.torrentleech.org/<RSS_KEY>` |
| Ativar RSS | [Guia RSS](https://wiki.torrentleech.org/doku.php/rss_-_how_to_automatically_download_torrents_with_utorrent) |
| Configurar IRC | [Guia IRC](https://wiki.torrentleech.org/doku.php/how_to_join_tl_irc) |
| Automatizar lançamentos | [Guia Autobrr do TorrentLeech](https://wiki.torrentleech.org/doku.php/autobrr) |
| Diagnosticar upload lento ou zerado | [Why Are My Uploads So Slow?](https://wiki.torrentleech.org/doku.php/why_your_uploads_are_stuck_at_zero) |
| Verificar conectividade | [Guia Connectable](https://wiki.torrentleech.org/doku.php/connectable) |
| Regras gerais | [Site Rules](https://wiki.torrentleech.org/doku.php/siterules) |
| Pontos e crédito de upload | [Marketplace da conta](https://www.torrentleech.org/profile/jgcl88/marketplace) |
| Torrents que exigem seed | [Hit and Runs da conta](https://www.torrentleech.org/profile/jgcl88/hnr) |
| Histórico de downloads e seed | [Snatchlist da conta](https://www.torrentleech.org/profile/jgcl88/snatchlist) |

A URL completa do feed está em **Edit profile → RSS Options**. Substitua `<RSS_KEY>` pela chave privada de 20 caracteres exibida no perfil. A chave fica no perfil e na configuração do Autobrr. O feed foi validado com 100 itens. Caso use um cliente para consultar RSS periodicamente, o guia oficial exige intervalo superior a cinco minutos.

O Autobrr recebe anúncios em tempo real pelo canal IRC `#tlannounces`. Quando um lançamento corresponde ao filtro, usa a chave RSS para obter o arquivo `.torrent` e o envia ao qBittorrent. A conexão IRC do bot `jgcl88_bot` foi validada como conectada, saudável e monitorando o canal.

### Ratio no TorrentLeech (wiki consultado em 2026-12-21)

- O ratio geral mínimo é 0,4 após 6 GB contabilizados de download. A regra de Hit and Run exige ratio 1:1 por torrent ou o tempo mínimo de seed da classe da conta, sendo 10 dias para usuários Registered. Isso também se aplica a FreeLeech. [Ratio](https://wiki.torrentleech.org/doku.php/user.ratio), [Hit and Run](https://wiki.torrentleech.org/doku.php/hnr)
- FreeLeech contabiliza o upload sem somar o download ao ratio geral. Priorize lançamentos recentes com demanda real. O número de leechers pode incluir peers que baixaram apenas parte de um pacote. [FreeLeech](https://wiki.torrentleech.org/doku.php/freeleech), [Erros comuns](https://wiki.torrentleech.org/doku.php/common_mistakes)
- Os TL Points acumulam mesmo com zero leechers. A taxa base é 0,04 ponto por hora por torrent ativo de pelo menos 10 MB, baixado integralmente pelo TorrentLeech. Há bônus por tamanho, classe e raridade, e limite de 200 torrents elegíveis simultâneos. Cross-seeding de arquivos correspondentes gera crédito de upload quando há transferência, mas não acumula TL Points. A troca de 90 pontos por 1 GB ou 300 pontos por 5 GB de crédito de upload estava disponível no wiki. Os cinco torrents completos verificados poderiam render cerca de 5,15 pontos por dia continuamente em Registered, se elegíveis. [TL Points](https://wiki.torrentleech.org/doku.php/tl_points)
- Atender pedidos de reseed de conteúdo disponível rende 120% de crédito no primeiro envio completo. [Reseed requests](https://wiki.torrentleech.org/doku.php/reseed_requests)

### Diagnóstico de upload zerado e WARP (2026-12-19)

Uma segunda verificação encontrou cinco torrents, quatro em seed forçado e um download parado. Os arquivos existentes somavam 87,3 GB baixados e zero bytes enviados. O qBittorrent tinha upload global e por torrent sem limite. Havia 439 seeders e um leecher reportado no conjunto, com zero leechers conectados.

A porta TCP 51413 estava acessível de fora da rede. O teste em [portchecker.io](https://portchecker.io/) retornou aberta e o `tcpdump` na interface `enp2s0` confirmou a chegada de um SYN externo ao mini-PC. O Redmi tinha WAN privada na rede da Vivo e os dois encaminhamentos TCP/UDP estavam configurados. Três envios HTTPS ao endpoint de teste da Cloudflare, de 25 MB cada, mediram 248,8 a 292,2 Mbps.

Foi realizado um teste de envio BitTorrent com dois torrents privados sintéticos de 8 MiB, sem tracker público, e um peer controlado pela internet. A integridade do conteúdo recebido foi verificada por SHA-256.

| Medição | qBittorrent direto | qBittorrent via WARP |
|---|---|---|
| Upload controlado | 44,39 Mbps (1,512 s) | 45,90 Mbps (1,462 s) |
| Arquivo recebido | 8 MiB, íntegro | 8 MiB, íntegro |
| Nós DHT | 346 | 0 |
| Estado de conexão | `connected` | `firewalled` |
| Upload dos torrents existentes | 0 bytes | 0 bytes durante 90 s |

O peer do teste direto chegou à porta pública do mini-PC pela saída do WARP, enquanto o teste via proxy fez o qBittorrent iniciar a conexão com um receptor controlado nessa porta. Na repetição via proxy, a criptografia do protocolo BitTorrent foi desabilitada temporariamente para compatibilidade com o peer de teste, mantendo o túnel MASQUE criptografado. As rotas e os sentidos de estabelecimento das conexões eram diferentes, e houve uma medição bem-sucedida em cada condição. O resultado comprova que o upload BitTorrent direto funciona e não indicou vantagem relevante do WARP. O upload zerado dos torrents existentes é compatível com a ausência de leechers conectados. Um limite seletivo de velocidade exigiria medições repetidas com trajetos e condições comparáveis.

#### Como o proxy do WARP foi testado

O `warp-cli` 2026.9.3927.0 já estava instalado com MASQUE e desconectado. Foi usado em modo proxy local para direcionar apenas o tráfego configurado no qBittorrent pelo túnel. O proxy escuta em `127.0.0.1:40000` no host, inacessível diretamente do container. A rede Docker `media-automation` tinha gateway `172.28.0.1`, interface `br-731d14bf7021` e IP do qBittorrent `172.28.0.3`.

- `warp-cli mode proxy`, `warp-cli proxy port 40000` e `warp-cli connect`.
- Regra temporária do UFW restrita ao IP do qBittorrent e à porta TCP 40000 do gateway.
- Serviço transitório `qbittorrent-warp-test.service` com `systemd-socket-activate -l 172.28.0.1:40000 /usr/lib/systemd/systemd-socket-proxyd 127.0.0.1:40000`.
- No qBittorrent, SOCKS5 em `172.28.0.1:40000`, proxy para BitTorrent, peers e resolução de nomes habilitado e protocolo de peers TCP. A consulta a `https://www.cloudflare.com/cdn-cgi/trace` confirmou `warp=on` via SOCKS5 e `warp=off` nas conexões diretas do host e do Sonarr. O qBittorrent registrou erros SOCKS5 `End of file` durante o teste, e o DHT perdeu todos os nós.

**Decisão: manter o WARP desconectado e o qBittorrent em conexão direta.** Foram restauradas as preferências originais, removidos o serviço transitório, a regra temporária do UFW, os torrents e os arquivos sintéticos. A porta TCP 51413 voltou a ser validada externamente, o qBittorrent ficou conectado e o DHT começou a recuperar nós. Os cinco torrents originais foram preservados. O contador global de upload da sessão inclui os 16 MiB sintéticos do diagnóstico. [Modos do WARP](https://developers.cloudflare.com/warp-client/warp-modes/)

## Autobrr e automação do TorrentLeech (2026-12-21)

O Autobrr roda em Docker no Compose de `/Projects/media`, com a imagem oficial `ghcr.io/autobrr/autobrr:v1.93.0` fixada por digest, usuário/grupo 1000 e rede `media-automation`. A interface é [autobrr.home.joaogabriel.org](https://autobrr.home.joaogabriel.org/), disponível pela LAN. A configuração persistente fica em `/Projects/media/autobrr/config/`, ignorada pelo Git. A senha do usuário `gabriel` está no Keychain do Mac, no item `autobrr-minipc`. Para copiá-la à área de transferência:

```bash
/usr/bin/security find-generic-password -s autobrr-minipc -a gabriel -w | /usr/bin/pbcopy
```

O acesso RSS estava desativado no perfil do TorrentLeech. Foi habilitado em **Edit profile → RSS Options → Enable RSS Access**, e a chave RSS de 20 caracteres foi obtida pelo perfil e validada (HTTP 200, feed com 100 itens). A chave RSS fica no banco persistente do Autobrr. O bot `jgcl88_bot` conecta por TLS a `irc.torrentleech.org:7021` e monitora `#tlannounces`, com o indexador TorrentLeech habilitado. A chave RSS é distinta da passkey de anúncio dos torrents. [Guia do TorrentLeech para o Autobrr](https://wiki.torrentleech.org/doku.php/autobrr)

| Configuração | Valor |
| --- | --- |
| Filtro ativo | TorrentLeech FreeLeech (até 30 GB) |
| Tamanho | 10 MB a 30 GB por torrent |
| Quantidade | Sem limite total (`max_downloads=0`) |
| Delay | 5 segundos após o anúncio |
| Cliente | `http://qbittorrent:8082`, máximo de 1 download ativo para aceitar novo torrent |
| Categoria e tag | `autobrr` |
| Espaço livre | Tamanho do anúncio mais 300 GB decimais de reserva |

O script `/Projects/media/ops/autobrr-space.sh` usa `df -Pk` na partição real dos downloads montada em modo somente leitura no Autobrr. O filtro externo recebe `{{.Size}}`, o tamanho anunciado em bytes, e exige espaço para esse torrent mais 300 GB (300.000.000.000 bytes). Um tamanho ausente ou inválido é rejeitado. Essa reserva deixa espaço para os downloads do Sonarr, Radarr e demais torrents. A proteção global do MiniPC pausa downloads a 150 MB livres e retoma acima de 1 GB. Torrents completos permanecem disponíveis para seed. [Macros de filtros do Autobrr](https://autobrr.com/filters/macros).

Validação inicial em 21/12: login HTTPS, teste do cliente qBittorrent, teste de aprovação e rejeição da reserva de disco, filtro ativo, indexador habilitado, IRC conectado e saudável, canal monitorado, cartão e checagem do Autobrr no painel local e público. A configuração inicial limitava o filtro a 3 GB por torrent, cinco downloads no total (EVER) e reserva de 25 GiB. Após a expansão do disco, Gabriel escolheu 30 GB por torrent, sem limite total, e reserva de 300 GB. A alteração foi validada pela API e pelo banco do Autobrr, pelos testes de limite do script no contêiner e pelos testes unitários do protetor de disco. Um anúncio FreeLeech de 22,8 GB foi aceito e chegou ao qBittorrent na categoria `autobrr`. Na primeira verificação, o torrent estava em `stalledDL` e ambos os trackers retornavam `unregistered torrent`, com progresso zero. Na consulta seguinte, em 21/12/2026, esse torrent já estava a 100% e enviando dados, com ambos os trackers funcionando. Outros três torrents do Autobrr estavam completos e em upload, e um de 18,13 GB estava baixando com os trackers ativos. O caso resolveu sem alteração de configuração. É compatível com o atraso entre o anúncio via IRC e o registro do torrent no tracker, relatado por outros usuários do TorrentLeech no [repositório do Autobrr](https://github.com/autobrr/autobrr/discussions/1676). Commits publicados em `main`: mídia `0627f6c` e `d0762d9`, painel `8bc3a04`. Consulte o [README do Compose de mídia](https://github.com/jgcl/media) e a [documentação do Autobrr](https://autobrr.com/).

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
- Relacionadas: [[acesso-remoto-cloudflare]], [[roteadores]], [[ssh-keychain]], [[armazenamento-minipc]]
