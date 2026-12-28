---
title: Roteadores da rede doméstica
aliases: [roteadores, modem da Vivo, modem da Goin, cofres dos roteadores]
tags: [rede-domestica, roteador, kcenv, dual-wan, dns, adguard, upnp]
status: active
created: 2026-12-04
updated: 2026-12-28
---
# Roteadores da rede doméstica

O Redmi recebe as duas WANs por cabo, uma do roteador da Vivo e outra do roteador da Goin. Em 2026-12-24, a Vivo estava desconectada e o mini-PC alcançava o novo roteador da Goin pelo Redmi. O NetworkManager conecta automaticamente ao perfil `Auto JOAOGABRIEL2` com prioridade `110`, acima de `Goin reserva` (prioridade `100`).

## Cabo no Goin e Wi-Fi no Xiaomi desde 2026-12-28

O MiniPC usa as duas conexões simultaneamente. O cabo está ligado direto ao Goin. O Wi-Fi `JOAOGABRIEL2` mantém o acesso pela LAN do Xiaomi.

| Conexão | Interface | IP recebido por DHCP | Gateway | Métrica |
|---|---|---|---|---|
| Cabo no Goin | `enp2s0` | `192.168.1.1` | `192.168.1.254` | 100 |
| Wi-Fi no Xiaomi | `wlp3s0` | `192.168.31.153` | `192.168.31.1` | 600 |

O perfil `Wired connection 1` usa DHCP. A rota padrão passa pelo Goin. O [script do NetworkManager](../../../deploy/rede-domestica/minipc/90-minipc-lan) mantém `192.168.31.147/32` no Wi-Fi para o SSH, o AdGuard e os serviços locais. O Avahi anuncia os nomes `.local` por `wlp3s0`. Com o cabo ativo a 1 Gb/s, confirmei a rota, o acesso por `ssh dev`, o DNS e o painel em `192.168.31.147`. A reserva de `.153` no Redmi ainda precisa ser confirmada. [Configuração da rede](../../../deploy/rede-domestica/README.md)

### Speedtest por interface no Grafana

O painel [Internet Speed](https://grafana.joaogabriel.org/d/MBmaYd9Wk) mostra download, upload, latência e jitter para cada conexão. O coletor roda a cada 30 minutos. Na hora cheia testa o cabo e na meia hora testa o Wi-Fi. Cada interface recebe um teste por hora. O painel [Mini-PC · Visão do host](https://grafana.joaogabriel.org/d/minipc-host?viewPanel=27) mostra o tráfego real por interface.

O contêiner `prometheus-speedtest-exporter` em `/Projects/grafana` usa a rede do host e passa `--interface` ao Speedtest. O coletor valida a interface informada pelo programa e grava o resultado no volume `speedtest_metrics`. O Node Exporter lê os arquivos a cada 30 segundos. O alerta `SpeedtestScrapeMissing` acompanha a falta de medições bem-sucedidas por 125 minutos em cada interface.

O servidor SuperNet-ES (`9417`) usa o IPv4 `131.255.144.3` de `test4.supernetes.com.br` no Compose. A rota IPv6 existe só pelo cabo. A rotação anterior falhou em 8 dos últimos 12 testes. A série **Histórico** preserva as medições anteriores sem identificação de interface. Os quatro gráficos conectam os pontos de cada série com linhas contínuas, inclusive nos intervalos sem coleta. [Configuração dos gráficos](https://github.com/jgcl/grafana/commit/bed4c0679afc8fa3a68ac913a71c12b424fe8c88)

| Validação em 2026-12-28 | Download | Upload | Latência | Jitter |
|---|---:|---:|---:|---:|
| Cabo no Goin | 649,3 Mb/s | 328,1 Mb/s | 9,749 ms | 0,083 ms |
| Wi-Fi no Xiaomi | 227,3 Mb/s | 345,9 Mb/s | 11,548 ms | 0,692 ms |

Para conferir as medições no MiniPC, execute `docker compose logs --tail 4 prometheus-speedtest-exporter` em `/Projects/grafana`. [Configuração do Speedtest no Grafana](https://github.com/jgcl/grafana/blob/e5d1f43e8e7b243c867a07cf3066aa13bded3858/README.md#speedtest-por-interface)

### Próxima etapa com a Vivo

- [ ] Quando a internet da Vivo estiver ativa, adicionar uma terceira série chamada **Vivo** aos quatro gráficos de **Internet Speed**, ao lado de **Goin · Cabo** e **Xiaomi · Wi-Fi**. O eixo X representa o horário dos testes.
- [ ] Confirmar qual rota sai pela Vivo antes de identificar as medições. Se o Redmi gerenciar os dois links, a interface `wlp3s0` sozinha identifica o Wi-Fi do Xiaomi. Verificar qual WAN o Redmi usou durante o teste.

### Configuração anterior em 2026-12-27

O Redmi ofereceu `192.168.31.147` à Ethernet e `192.168.31.153` ao Wi-Fi. A primeira reconexão pelo cabo detectou o próprio Wi-Fi usando `.147` e recebeu `.148`. Configurei `Wired connection 1` com o IP reservado `192.168.31.147/24`, gateway `192.168.31.1` e `ipv4.dad-timeout=0` para esse perfil. O Wi-Fi usa DHCP. Os dois perfis usam o AdGuard como DNS, com `.147` no cabo e `.147` e `.153` no Wi-Fi.

O script adicionava `.147/32` ao Wi-Fi do Redmi quando o cabo saía e removia o endereço extra quando o cabo voltava. O IP do DHCP continuava como origem da rota padrão do Wi-Fi. O script anunciava a mudança por ARP. O [runbook](../../../deploy/rede-domestica/README.md) documenta a instalação e o ajuste `net.ipv4.ip_nonlocal_bind=1` do host. Esse ajuste permite que o Docker publique as portas mesmo quando um dos IPs está ausente no boot.

Com o cabo ligado, desativei o perfil Ethernet e confirmei a rota pelo Wi-Fi e a resposta DNS e HTTPS nos dois IPs. Reativei o cabo e confirmei `.147` em `enp2s0` e `.153` em `wlp3s0`. O DHCP da LAN continua anunciando `.147` e `1.1.1.1`.

## Equipamentos e painéis locais

| Entrada no `kcenv` | Equipamento | Firmware | Hardware | Painel local |
|---|---|---|---|---|
| `xiaomi` | Xiaomi Redmi AX5400, versão chinesa | MiWiFi estável `1.0.95` | `RB04` | `http://192.168.31.1/` |
| `vivo` | Askey RTF8115VW | `BR_SG_g14.17_RTF_TEF001_V9.21_V023` | `REV5` | `http://192.168.15.1/` |
| `goin` | Nokia | A confirmar | A confirmar | `http://192.168.1.254/` |

O Nokia substituiu o FiberHome HG6245D (firmware `RP2661`, hardware `WKE2.094.277A01`), que usava `http://192.168.1.1/`. Em 2026-12-04, os três painéis da época aceitaram login com as credenciais cadastradas pelo `kcenv` no Mac. O Redmi aceitou o login por HTTPS. Na Vivo e na Goin, o teste usou HTTP local.

## UPnP

Estado confirmado em 2026-12-19 a partir do mini-PC na LAN do Xiaomi.

| Roteador | UPnP | Verificação |
|---|---|---|
| Xiaomi Redmi AX5400 | Habilitado | Resposta SSDP na porta UDP 1900, descrição IGD em `http://192.168.31.1:5351/rootDesc.xml` (MiniUPnPd 2.1) e consulta SOAP `GetStatusInfo` com HTTP 200 e estado `Connected`. |
| Vivo Askey RTF8115VW | Habilitado | Estava desabilitado. Foi ativado pelo painel, que confirmou o novo estado. Depois da alteração, respondeu à consulta SSDP com `HTTP/1.1 200 OK`. |

### Painel e API local da Vivo

Em **Configurações → Rede Local → UPNP**, selecione **Habilitado** e clique em **Salvar**. O painel autenticado em `http://192.168.15.1/settings-local-network.asp` informa o estado na variável JavaScript `uPNP` (`0` desabilitado, `1` habilitado).

O login usa o formulário em `/` e o endpoint `POST /cgi-bin/te_acceso_router.cgi`, com `curWebPage=/index.asp` e os campos `loginUsername` e `loginPassword` transformados pelo XOR de cada caractere com `0x1f`, conforme `/js/tools.js`. O formulário também envia dois campos `textfield`, com o usuário e a senha originais, nessa ordem. Preserve os cookies da sessão.

Para salvar pelo endpoint do painel, leia as variáveis `sessionKey` e `curWebPage` da página de rede local e faça `GET /cgi-bin/te_upnp.cmd` com esses dois parâmetros e `enblUpnp=1` (habilitar) ou `enblUpnp=0` (desabilitar). Reabra a página de rede local para confirmar `uPNP`. A consulta SSDP unicast ao IP do roteador na porta UDP 1900 pode confirmar o serviço, usando `M-SEARCH` com `ST: urn:schemas-upnp-org:device:InternetGatewayDevice:1`.

### Encaminhamento de porta para seed

Em 2026-12-19, a Vivo tinha IPv4 público, e a WAN do Redmi usava `192.168.15.8`. Foram criadas regras UPnP para a porta fixa `51413` TCP e UDP nos dois roteadores, substituindo as regras de 6881, que foram removidas.

| Roteador | Destino interno | Concessão |
| --- | --- | --- |
| Vivo | `192.168.15.8:51413` (WAN do Redmi) | 24 horas |
| Redmi | `192.168.31.147:51413` (mini-PC) | Sem prazo |

O firmware da Vivo devolve porta interna zero em `GetSpecificPortMappingEntry`. A consulta `GetGenericPortMappingEntry` confirmou os destinos corretos. A renovação exige remover e recriar a regra existente, pois `AddPortMapping` devolve `ConflictInMappingEntry` ao tentar renovar diretamente. O script `/Projects/media/ops/seed_port.py` descobre os serviços IGD via SSDP, mantém as regras e verifica o resultado. O cron do usuário `gabriel` automatiza o processo.

A conexão TCP de fora da rede para 51413 foi validada com sucesso. O encaminhamento pela Goin e a conectividade UDP externa ainda não foram testados. A configuração do cliente e a estratégia de ratio estão na nota [[midia-minipc]].

## DNS anunciado pelo DHCP

| Rede | DNS IPv4 primário | DNS IPv4 secundário |
|---|---|---|
| Xiaomi | `192.168.31.147` (AdGuard Home no mini-PC) | `1.1.1.1` (Cloudflare) |
| Vivo | `192.168.15.1` (resolvedor do modem em modo automático) | |
| Goin | `177.154.160.2` | `177.154.167.2`, `8.8.8.8` e `8.8.4.4` |

Em 2026-12-27, a concessão DHCP do Wi-Fi do MiniPC confirmou que o Redmi anuncia `192.168.31.147` e `1.1.1.1` como servidores DNS. Em uma consulta direta ao Redmi (`192.168.31.1`), o nome `minipc.local.joaogabriel.org` retornou dois registros A, `192.168.31.147` e `192.168.31.153`. A consulta ao `1.1.1.1` retornou `NXDOMAIN`.

A opção 6 do DHCP permite anunciar três servidores DNS. O [guia da Xiaomi](https://cdn.cnbj1.fds.api.mi-img.com/ics-resources/articles/60516fba5078534fd7632cbe.html) não confirma se o painel do Redmi AX5400 com firmware `1.0.95` aceita um terceiro endereço. [RFC 2132, seção 3.8](https://www.rfc-editor.org/rfc/rfc2132#section-3.8)

**Recomendação pendente:** após confirmar a reserva de `192.168.31.153` para o Wi-Fi do MiniPC, anunciar os dois IPs do AdGuard no DHCP e manter `1.1.1.1` entre os servidores upstream do AdGuard. Mesmo em terceiro lugar, o DNS público pode receber consultas de clientes e falhar para `*.local.joaogabriel.org`. Os dois IPs dependem da mesma instância do AdGuard. O DHCP do Redmi continua com os valores da tabela.

Em 2026-12-11, o painel da Vivo mostrou **Servidor DNS Específico** desativado. O Redmi usava `192.168.15.1` como DNS na WAN da Vivo. No Wi-Fi do Redmi, a concessão do Mac trouxe os dois DNS da tabela. Grafana, Bufunfa e AdGuard responderam por HTTPS em `192.168.31.147`.

- [ ] Testar o DNS de reserva `1.1.1.1` na LAN do Redmi. Em `/Projects/adguard` no mini-PC, parar o AdGuard Home com `docker compose stop adguardhome`, verificar a abertura de um domínio externo fora do cache num cliente com a concessão atual e religar com `docker compose start adguardhome`.

Em 2026-12-24, o Mac recebeu os quatro DNS da tabela pelo DHCP do novo roteador Goin em `192.168.1.254`. O serviço `goin-dns` estava parado no mini-PC.

Na configuração anterior, o DHCP da Goin distribuía endereços de `192.168.1.2` a `192.168.1.253`. O perfil `Goin reserva` obtinha um IP por DHCP e também usava um endereço fixo fora dessa faixa. O serviço `goin-dns` em `/Projects/adguard/docker-compose.yml` recebia DNS no endereço fixo pela porta `53` por UDP e TCP e encaminhava as consultas ao AdGuard Home na rede do Docker. Depois de reiniciar a Goin, a nova concessão do mini-PC trouxe os dois DNS na ordem da tabela. Consultas diretas aos três resolvedores responderam.

## HTTPS local no mini-PC

Na LAN do Xiaomi, o AdGuard aponta `grafana.joaogabriel.org`, `bufunfa.joaogabriel.org` e `adguard.joaogabriel.org` para `192.168.31.147`. O Caddy atende em `443` com certificados do Let's Encrypt. A Goin usa a resolução pública; de fora, os túneis da Cloudflare atendem os mesmos nomes.

Em 2026-12-06, o teste com cada túnel parado confirmou que os três serviços respondem pela LAN com TLS válido. A emissão e a renovação dos certificados dependem do DNS público, mas o HTTPS local funciona com os certificados válidos já armazenados no mini-PC. Veja o [runbook do deploy](../../../deploy/rede-domestica/README.md) para as regras, os contêineres e os testes.

### Domínios `*.local.joaogabriel.org`

O AdGuard responde aos clientes da LAN do Xiaomi com dois registros A, `192.168.31.147` e `192.168.31.153`, para `*.local.joaogabriel.org`. A porta 53 atende TCP e UDP nos dois IPs. O Caddy serve os mesmos serviços de `*.home.joaogabriel.org` com certificado wildcard próprio do Let's Encrypt. O DNS público `1.1.1.1` não resolve o novo sufixo. Use o AdGuard para acessar [minipc.local.joaogabriel.org](https://minipc.local.joaogabriel.org/).

Em 2026-12-27, o painel respondeu HTTP 200 com TLS válido nos dois IPs. O painel indicou 20 serviços disponíveis, com Vivo e Autobrr fora do ar. Os sete túneis estavam saudáveis. A consulta ao AdGuard também confirmou os dois registros por TCP e UDP.

### Domínios `*.home.joaogabriel.org`

Na LAN do Xiaomi (`192.168.31.0/24`), o AdGuard resolve `*.home.joaogabriel.org` para `192.168.31.147`. O Caddy serve HTTPS com um certificado wildcard do Let's Encrypt e usa a Cloudflare para publicar o TXT temporário do desafio DNS-01. O Caddy aceita acesso a esses serviços apenas pela LAN do Xiaomi. Os 21 endereços estão listados em **HTTPS local** no [painel do MiniPC](https://minipc.home.joaogabriel.org/).

Na zona pública da Cloudflare, o registro `A` para `*.home.joaogabriel.org` tem valor `192.168.31.147` e modo **DNS only** (nuvem cinza). O IP privado é visível no DNS público. O acesso HTTPS ao MiniPC continua pela LAN do Xiaomi.

### Acesso web aos roteadores

Em 2026-12-19, os painéis da Vivo e do Xiaomi ganharam três endereços HTTPS cada. Em 2026-12-24, a Goin passou a usar o mesmo esquema.

| Roteador | Público (Cloudflare Access) | HTTPS local | Privado (CA interna do Caddy) |
|---|---|---|---|
| Vivo | [vivo.joaogabriel.org](https://vivo.joaogabriel.org/) | [vivo.home.joaogabriel.org](https://vivo.home.joaogabriel.org/) | [vivo.local](https://vivo.local/) |
| Goin | [goin.joaogabriel.org](https://goin.joaogabriel.org/) | [goin.home.joaogabriel.org](https://goin.home.joaogabriel.org/) | [goin.local](https://goin.local/) |
| Xiaomi | [xiaomi.joaogabriel.org](https://xiaomi.joaogabriel.org/) | [xiaomi.home.joaogabriel.org](https://xiaomi.home.joaogabriel.org/) | [xiaomi.local](https://xiaomi.local/) |

O Caddy encaminha para `192.168.15.1:80` (Vivo), `192.168.1.254:80` (Goin) e `192.168.31.1:80` (Xiaomi). Para os domínios públicos, o túnel `minipc` exige o JWT da aplicação **Roteadores domésticos**, com política de acesso restrita a `gabriel@joaogabriel.org`. Na LAN do Xiaomi, todos os nomes resolvem para o Caddy em `192.168.31.147`; os nomes .local também são anunciados por mDNS e usam a CA interna instalada no dispositivo. O login no roteador usa as credenciais do próprio equipamento.

Em 2026-12-24, o Chrome abriu a tela de login da Goin nos dois endereços locais e no domínio público após autenticação no Cloudflare Access. O cadastro da Goin no Keychain do Mac foi atualizado pelo `kcenv`. Após enviar as credenciais, o navegador voltou à tela de login tanto pelo IP direto quanto pelo domínio `.home.joaogabriel.org`. O cartão **Roteador Goin** indica a disponibilidade da página inicial.

Em 2026-12-19, foram validados os seis endereços da Vivo e do Xiaomi na LAN, os dois caminhos externos autenticados pelo Access e o login nos dois roteadores pelo navegador nos endereços `.home.joaogabriel.org`. A CA `Caddy Local Authority - 2026 ECC Root` foi instalada no chaveiro de login do Mac com confiança SSL, após comparar o certificado obtido via SSH com o entregue pelo Caddy. O Chrome confirmou HTTP 200 nos dois nomes .local sem alerta de certificado. Os cartões e os indicadores de disponibilidade estão no painel [minipc.joaogabriel.org](https://minipc.joaogabriel.org/). Em telas estreitas, o botão **Mostrar descrições** expande ou recolhe as descrições dos cartões.

### DNS do Chrome

Em 2026-12-17, o Chrome com DNS seguro da Cloudflare retornou `DNS_PROBE_FINISHED_NXDOMAIN` para o painel. Selecionar **OS default (when available)** em **Use secure DNS** (**Usar DNS seguro**) em `chrome://settings/security` fez o Chrome usar o DNS do sistema e consultar o AdGuard. Após publicar o registro `A` wildcard, o painel também abriu no Chrome com DNS seguro da Cloudflare. Se o navegador ainda mostrar o erro anterior, use **Clear host cache** em `chrome://net-internals/#dns`.

Em 2026-12-06, com os túneis parados, a mesma configuração de DNS da Cloudflare também causou `Error 1033` nos domínios públicos de Grafana, Bufunfa e AdGuard. Com o DNS do sistema, o perfil temporário do Chrome recebeu `200` dos três serviços por `192.168.31.147`.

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
- Relacionadas: [[redmi-ax5400]], [[kcenv]], [[acesso-remoto-cloudflare]], [[financeiro2]], [[midia-minipc]]
