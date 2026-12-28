# Acesso local aos serviços

O Caddy serve HTTPS em `192.168.31.147:443` e `192.168.31.153:443` para a LAN do Xiaomi. Ele alcança Grafana, Bufunfa, AdGuard e os serviços de mídia pelas redes Docker correspondentes, que precisam existir antes de subir o Caddy. As redes externas de mídia são `media-automation`, usada nas integrações, e `jellyfin-proxy`, usada pelo Caddy para o Jellyfin. Crie as duas com `docker network create <rede>` se ainda não existirem. Os serviços de mídia compartilham [um Compose e um túnel](https://github.com/jgcl/media) em `/Projects/media` no MiniPC. A biblioteca e os downloads ficam em `/Projects/media/data`. O painel do AdGuard também está disponível diretamente na porta `80`. A rede Goin usa a resolução pública pelo proxy DNS de `192.168.1.254`.

## Cabo no Goin e Wi-Fi no Xiaomi

O perfil `Wired connection 1` usa DHCP no Goin pela interface `enp2s0`. A métrica 100 dá prioridade ao cabo para o tráfego de internet. O perfil `Auto JOAOGABRIEL2` usa DHCP no Xiaomi pela interface `wlp3s0`, com métrica 600. Quando o cabo sai, o Wi-Fi assume a rota padrão.

O Xiaomi distribui `192.168.31.147` e `1.1.1.1` aos clientes. O script do NetworkManager mantém `192.168.31.147/32` no Wi-Fi enquanto o MiniPC estiver no Xiaomi e anuncia o endereço por ARP. O Wi-Fi usa o IP do DHCP (`192.168.31.153`) como origem. Os dois perfis usam o AdGuard para resolver os nomes internos.

Com o cabo desconectado, configure o perfil da Ethernet e depois conecte o cabo a uma porta LAN do Goin.

```sh
sudo nmcli connection modify "Wired connection 1" \
  ipv4.method auto ipv4.addresses "" ipv4.gateway "" ipv4.dad-timeout -1 \
  ipv4.route-metric 100 ipv4.dns 192.168.31.147 ipv4.ignore-auto-dns yes \
  ipv6.route-metric 100 ipv6.ignore-auto-dns yes
ip -4 route get 1.1.1.1
ip -4 address show dev wlp3s0
```

Com o cabo ativo, a rota para a internet deve usar `enp2s0` pelo gateway `192.168.1.254`. O endereço `192.168.31.147` deve aparecer em `wlp3s0`.

Para instalar no MiniPC, use o diretório deste Compose. A opção `ip_nonlocal_bind` permite que o Docker publique as portas nos dois IPs mesmo se uma interface estiver desconectada durante o boot. Ela vale para todo o host. O script requer o BusyBox do Linux Mint.

```sh
sudo install -m 0644 minipc/90-minipc-lan.conf /etc/sysctl.d/90-minipc-lan.conf
sudo sysctl -p /etc/sysctl.d/90-minipc-lan.conf
sudo install -m 0755 minipc/90-minipc-lan /etc/NetworkManager/dispatcher.d/90-minipc-lan
sudo /etc/NetworkManager/dispatcher.d/90-minipc-lan wlp3s0 up
```

No `/Projects/adguard/.env`, defina `ADGUARD_BIND_IP=192.168.31.147` e `ADGUARD_WIFI_IP=192.168.31.153`. Confira a concessão do Wi-Fi ao trocar o roteador. Se o DHCP mudar o IP, ajuste o segundo endereço no AdGuard, no Compose do Caddy, no Caddyfile e nas regras DNS.

## Certificados e implantação

No mini-PC, salve um token com `Zone:DNS:Edit` e `Zone:Zone:Read`, restrito a `joaogabriel.org`, em `~/.config/caddy/rede-domestica/cloudflare-token` com permissão `0600`. O volume `caddy_data` guarda os certificados e as chaves entre recriações do contêiner. Mantenha esse volume para o acesso durante quedas de internet.

Execute no diretório deste Compose.

```sh
docker compose up -d --build caddy
docker compose logs caddy
```

De um cliente na LAN, confira os certificados antes de ajustar o DNS.

```sh
for host in grafana bufunfa adguard jellyfin; do
  domain="$host.joaogabriel.org"
  curl -fsS -o /dev/null -w '%{http_code}\n' \
    --resolve "$domain:443:192.168.31.147" "https://$domain/"
done
```

No AdGuard Home, acrescente o conteúdo de [adguard-rewrites.txt](adguard-rewrites.txt) em **Filtros → Regras de filtragem personalizadas**. Confirme que os domínios resolvem para `192.168.31.147` via DNS do Xiaomi e abra os serviços por HTTPS. Para reverter, remova as linhas desse arquivo do AdGuard, confirme a resolução pública e pare o serviço com `docker compose stop caddy`.

## HTTPS local com certificado público

Na LAN do Xiaomi, o AdGuard devolve dois registros A para `*.local.joaogabriel.org`. O Caddy atende os mesmos serviços de `*.home.joaogabriel.org` com outro certificado wildcard do Let's Encrypt. Para testar os dois endereços com o Wi-Fi ativo, execute

```sh
for ip in 192.168.31.147 192.168.31.153; do
  dig @"$ip" minipc.local.joaogabriel.org A +short
  dig @"$ip" minipc.local.joaogabriel.org A +short +tcp
  curl -fsS --resolve "minipc.local.joaogabriel.org:443:$ip" https://minipc.local.joaogabriel.org/api/status
done
```

Na LAN do Xiaomi, abra [minipc.home.joaogabriel.org](https://minipc.home.joaogabriel.org/) e use os links **HTTPS local**. A regra `*.home.joaogabriel.org` no AdGuard aponta os nomes para `192.168.31.147` para clientes de `192.168.31.0/24`. Na zona pública `joaogabriel.org` da Cloudflare, o registro `A` de nome `*.home` publica o mesmo IP privado em modo **DNS only**. Isso permite a resolução também pelo DNS seguro do Chrome. O Caddy emite e renova o wildcard do Let's Encrypt por DNS-01, publicando o TXT temporário de validação na Cloudflare. Os serviços usam o certificado no Caddy do MiniPC e as rotas aceitam apenas a LAN do Xiaomi.

Ao adicionar um serviço, configure os endereços `<serviço>.home.joaogabriel.org` e `<serviço>.local.joaogabriel.org` no Caddy e atualize o link e a checagem no painel. Os wildcards do AdGuard e da Cloudflare já cobrem esse nome. As duas consultas abaixo devem retornar `192.168.31.147`. A checagem HTTPS deve rodar pela LAN.

```sh
dig @192.168.31.147 grafana.home.joaogabriel.org A +short
dig @1.1.1.1 grafana.home.joaogabriel.org A +short
curl -fsS https://grafana.home.joaogabriel.org/api/health
```

## Domínios .local

Na LAN do Xiaomi, abra [minipc.local](https://minipc.local/) para ver os serviços e seus endereços. O Caddy só aceita essas rotas de clientes na sub-rede `192.168.31.0/24` e emite os certificados pela CA interna. Na primeira visita, baixe o certificado raiz em [minipc.joaogabriel.org](https://minipc.joaogabriel.org/caddy-local-ca.crt) pela LAN, instale-o como certificado confiável no dispositivo e abra o endereço `https://` do serviço. A CA fica no volume persistente `caddy_data`.

O AdGuard responde aos nomes `.local` pelas regras personalizadas. O serviço `minipc-local-mdns` lê as mesmas regras versionadas e publica os nomes pelo Avahi na interface Wi-Fi `wlp3s0`. Instale a unidade no MiniPC a partir do diretório deste Compose.

```sh
sudo install -o root -g root -m 0644 minipc/minipc-local-mdns.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable --now minipc-local-mdns.service
```

Ao alterar os endereços, atualize as regras no AdGuard e reinicie `minipc-local-mdns.service` para anunciar a nova lista.

De um cliente na LAN, confirme os endereços com `dig @192.168.31.147 minipc.local A` e com o resolvedor do sistema. Teste o painel, os links e o status na porta HTTPS. O painel público também lista os serviços locais.

## Jellyfin na TV Samsung

No aplicativo da TV, use `http://192.168.31.147:8096` quando conectado à rede do Xiaomi. O Caddy publica essa porta nos dois IPs da LAN e aceita clientes da sub-rede `192.168.31.0/24`. Os endereços HTTPS `https://jellyfin.local/` e `https://jellyfin.joaogabriel.org/` continuam disponíveis.

## Monitoramento fora de casa

Prometheus, Alertmanager, cAdvisor, Node Exporter, Blackbox Exporter, Smokeping e Speedtest Exporter têm links públicos no painel. Eles usam o túnel `minipc`, que valida o token da aplicação **Monitoramento do MiniPC** no Cloudflare Access antes de encaminhar para o Caddy. As rotas de monitoramento escutam na porta interna `8080` e aceitam o conector na rede Docker `rede-domestica_minipc-tunnel` (`172.29.0.0/16`). O Blackbox Exporter disponibiliza as métricas. Na LAN, o AdGuard resolve os mesmos nomes `.joaogabriel.org` para o Caddy em `192.168.31.147`. O login do Cloudflare Access é exigido no caminho externo.

## Roteadores Vivo, Goin e Xiaomi

| Roteador | Origem HTTP | Público | HTTPS local | Privado |
|---|---|---|---|---|
| Vivo | `192.168.15.1` | [vivo.joaogabriel.org](https://vivo.joaogabriel.org/) | [vivo.home.joaogabriel.org](https://vivo.home.joaogabriel.org/) | [vivo.local](https://vivo.local/) |
| Goin | `192.168.1.254` | [goin.joaogabriel.org](https://goin.joaogabriel.org/) | [goin.home.joaogabriel.org](https://goin.home.joaogabriel.org/) | [goin.local](https://goin.local/) |
| Xiaomi | `192.168.31.1` | [xiaomi.joaogabriel.org](https://xiaomi.joaogabriel.org/) | [xiaomi.home.joaogabriel.org](https://xiaomi.home.joaogabriel.org/) | [xiaomi.local](https://xiaomi.local/) |

O Caddy envia o Host do IP de origem e adapta os redirecionamentos HTTP absolutos e os cabeçalhos Origin e Referer dos próprios aliases. Os roteadores rejeitam o Host externo. Pela LAN, o AdGuard e o Avahi apontam os aliases ao MiniPC. Fora da LAN, os CNAMEs públicos apontam ao túnel `minipc`, que encaminha os três hosts a `http://caddy:8080`. A aplicação **Roteadores domésticos** do Cloudflare Access protege os três hosts com a política de e-mail `gabriel@joaogabriel.org`; as regras de ingresso validam o JWT da aplicação (`originRequest.access.required: true`, time `jgcl88`). O login próprio de cada roteador continua necessário.

Para testar a disponibilidade, o painel consulta `/login.asp` na Vivo, `/` na Goin e `/cgi-bin/luci/web` no Xiaomi pelos domínios HTTPS locais. O Caddy usa a CA interna para os nomes .local, conforme a seção anterior.

## Painel do MiniPC

O painel está em `https://minipc.joaogabriel.org`. Na LAN do Xiaomi, o AdGuard aponta esse domínio para o Caddy local. Fora da LAN, o túnel dedicado `minipc` encaminha o domínio para `http://caddy:8080` com o host `minipc.joaogabriel.org`. A porta `8080` fica na rede Docker. No DNS público da Cloudflare, o CNAME de `minipc` aponta para o túnel com o proxy habilitado.

Guarde o token de execução do túnel em `~/.config/cloudflared/minipc/token`, com permissão `0444` para o usuário do conector conseguir ler o arquivo montado. Proteja o diretório `minipc` com permissão `0700`. Para subir o painel e o conector, execute no diretório deste Compose.

```sh
docker compose up -d --build caddy minipc-tunnel
```

O `minipc-status` consulta o AdGuard e testa os endereços `*.home.joaogabriel.org` por HTTPS a cada 30 segundos, com validação de certificado. O contêiner usa a rede do host para passar pela mesma restrição de LAN aplicada aos demais clientes. O painel marca os serviços que pedem login do Cloudflare Access fora da LAN. Em telas estreitas, as descrições dos cartões ficam recolhidas por padrão e o botão **Mostrar descrições** alterna a visibilidade. O cartão SSH verifica o endpoint de prontidão do seu túnel dedicado e o banner do servidor SSH. Veja o [deploy do SSH](../minipc-ssh/README.md). Para validar de um cliente na LAN, use `dig @192.168.31.147 minipc.joaogabriel.org A +short` e consulte `https://minipc.joaogabriel.org/api/status`. Para validar o caminho público, use a mesma URL com a resolução de um DNS público.

### Wi-Fi e clientes conectados

O painel consulta `/api/wifi` sem login pela LAN do Xiaomi e pelo túnel público. A resposta inclui SSID, frequência, canal e a lista de clientes com nome, IP, MAC e sinal. O coletor consulta `iw` e as concessões DHCP no host e grava esses dados em `/var/lib/minipc-wifi-status/wifi.json`, montado no Caddy para leitura. A PSK e a configuração do `hostapd` ficam fora do coletor e do contêiner.

No Cloudflare Access, a aplicação **Wi-Fi do MiniPC** tem uma política **Bypass** para todos, limitada a `/api/wifi`. No túnel `minipc`, a regra para `^/api/wifi$` aponta para `http://caddy:8081` com `originRequest.access.required` desativado. A regra geral do painel aponta para `http://caddy:8080`, que bloqueia essa consulta com `403`. As portas internas ficam na rede Docker.

Instale ou atualize o coletor no MiniPC a partir de `/Projects/claude_code`.

```sh
sudo install -D -o root -g root -m 0755 scripts/minipc-wifi-clientes.py /usr/local/libexec/minipc-wifi-clientes.py
sudo install -o root -g root -m 0644 deploy/rede-domestica/minipc/minipc-wifi-status.service \
  deploy/rede-domestica/minipc/minipc-wifi-status.timer /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl start minipc-wifi-status.service
sudo systemctl enable --now minipc-wifi-status.timer
docker compose -f deploy/rede-domestica/docker-compose.yml up -d --build --no-deps caddy
```

Confira a atualização com `systemctl status minipc-wifi-status.timer` e abra o painel pela LAN. Se os dados estiverem indisponíveis, consulte `journalctl -u minipc-wifi-status.service`.

## Validar sem os túneis

1. De um cliente no Wi-Fi do Xiaomi, confirme que o AdGuard retorna `192.168.31.147` na consulta `A` e não retorna um `AAAA` público. Por exemplo, para o Grafana:

   ```sh
   dig @192.168.31.147 grafana.joaogabriel.org A +short
   dig @192.168.31.147 grafana.joaogabriel.org AAAA +short
   curl -fsS -o /dev/null -w '%{http_code} %{remote_ip}\n' \
     https://grafana.joaogabriel.org/api/health
   ```

2. No mini-PC, pare o conector da tabela. O `media-cloudflared` atende aos seis domínios de mídia. Mantenha o Caddy, o AdGuard Home e o túnel privado `rede-domestica-cloudflared-1` ativos.
3. Repita o teste pela LAN sem forçar o IP. Compare com o caminho público e religue o conector após o teste. Confirme que a URL pública voltou a responder.

| Serviço | Conector público | Rota de teste pela LAN |
|---|---|---|
| Grafana | `home-network-monitoring-cloudflared-1` | `/login` e `/api/health` |
| Bufunfa | `bufunfa-frontend-cloudflared-1` | `/` e `/healthz` |
| AdGuard | `adguard-cloudflared-1` | `/login.html` |
| Jellyfin | `media-cloudflared` | `/health` |
| Seerr | `media-cloudflared` | `/api/v1/status` |
| Sonarr, Radarr e Prowlarr | `media-cloudflared` | `/ping` |
| qBittorrent | `media-cloudflared` | `/` |

Em 2026-12-06, com cada conector de Grafana, Bufunfa e AdGuard parado separadamente, as rotas desses serviços responderam `200` pela LAN com TLS válido. O caminho público retornou `502` e voltou a responder `200` após religar cada conector. Sem sessão, `/api/accounts` no Bufunfa e `/control/status` no AdGuard responderam `401` pela LAN.

O Caddy usa a Cloudflare apenas para o desafio DNS-01 do Let's Encrypt. O volume `caddy_data` permite servir os certificados válidos durante uma queda de internet. Um novo login do Bufunfa via Google ainda depende de internet.

### Chrome mostra `Error 1033` mesmo na LAN

Se o `curl` conecta a `192.168.31.147`, mas o Chrome mostra `Error 1033` da Cloudflare, confira **Usar DNS seguro** em `chrome://settings/security`. Um provedor público configurado no Chrome, como `chrome.cloudflare-dns.com`, ignora as respostas locais do AdGuard. Selecione **OS default (when available)** para usar o resolvedor do sistema. Com essa opção, um perfil temporário do Chrome recebeu `200` dos três serviços pelo IP local com os túneis parados. Se o Chrome ainda reutilizar o endereço antigo, limpe o cache em `chrome://net-internals/#dns` e as conexões em `chrome://net-internals/#sockets`, ou reinicie o navegador.
