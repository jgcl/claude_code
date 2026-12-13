---
title: Hotspot Wi-Fi no mini-PC
aliases: [hotspot minipc, MiniPC-5G-Test, Wi-Fi do mini-PC]
tags: [rede-domestica, minipc, wifi, hotspot, dhcp]
status: active
created: 2026-12-13
updated: 2026-12-13
---
# Hotspot Wi-Fi no mini-PC

A rede `MiniPC-5G-Test` usa `hostapd` e a Intel AX210 na interface virtual `wlap0`, com WPA3-Personal exclusivo e Wi-Fi 6 (802.11ax) em 5 GHz, canal 149 e 80 MHz. A interface original `wlp3s0` fica administrativamente ativa em modo cliente para a varredura regulatória. O SSID e a senha foram mantidos na migração para WPA3. O gateway é `10.42.0.1/24` e a internet sai pela Ethernet `enp2s0`. O DHCP entrega endereços de `10.42.0.20` a `10.42.0.120` e anuncia `1.1.1.1` e `1.0.0.1` como DNS. As três unidades do systemd são temporárias. Após reiniciar, use o procedimento de ativação novamente.

## Migração de 2026-12-13

1. Acessei o minipc como `gabriel` por SSH. Como `dev` não resolvia no Mac, usei `ssh -o HostName=192.168.31.147 -o StrictHostKeyChecking=yes gabriel@dev`. A autenticação de `sudo` veio do item `minipc-gabriel` do Keychain do Mac, por pipe.
2. Com Linux Mint 22.3, kernel `7.0.0-44-generic` e `hostapd` 2.10, `iw phy phy0 info` apresentou `HE Iftypes: AP, P2P-GO` na banda de 5 GHz. O AP que rodava com `wpa_supplicant` usava o canal 149 a 80 MHz. A varredura do Mac identificou `802.11ac` e a estação ligada ao AP reportou `VHT-MCS`.
3. Reduzi a permissão da configuração antiga `/tmp/wpa-ap.conf` de `0644` para `0600`. Derivei a PSK usada pelo `hostapd` da senha já configurada, pelo stdin de `wpa_passphrase`. A nova configuração ficou em `/run/minipc-wifi-test/hostapd.conf`, com permissão `0600`. Na primeira troca, `systemctl show` tentou reabrir o fragmento transitório já removido e interrompeu o procedimento. Para retomar, passei a esperar pela remoção dos arquivos de `/run/systemd/transient/` e só parei unidades que ainda existiam.
4. Testei `hostapd` no canal 149 a 80 MHz com `ieee80211ax=1`, `ht_capab=[HT40+]`, `vht_oper_chwidth=1` e `he_oper_chwidth=1`, com segmento central 155 para VHT e HE. O `hostapd` registrou o bloqueio reportado pelo driver como `Frequency 5745 (primary) not allowed for AP mode, flags: 0x20053 NO-IR`. O erro se repetiu usando o domínio BR já aplicado, inclusive após `iw dev wlp3s0 scan freq 5745 5765 5785 5805 passive`. Entre os testes, restaurei o AP, DHCP e NAT com `wpa_supplicant`. [Documentação do driver iwlwifi](https://wireless.docs.kernel.org/en/latest/en/users/drivers/iwlwifi.html)
5. Ativei `hostapd` no canal 6 a 20 MHz e recriei as unidades temporárias de DHCP e NAT. `hostapd_cli` retornou `state=ENABLED` e `ieee80211ax=1`. Uma varredura independente com CoreWLAN no Mac retornou `canal=6 ax=true ac=false`. O `dnsmasq` escutava na porta 67 em `wlp3s0`, e as regras de NAT, encaminhamento e isolamento da LAN estavam presentes. Nenhum dispositivo estava associado durante a checagem final, portanto a obtenção de IP e a navegação por um cliente ficaram pendentes.

O procedimento anterior para voltar ao Wi-Fi 5 em 5 GHz está na revisão `317c51d` desta nota. Desative o hotspot atual antes de usar aquele procedimento.

## Desempenho após a migração

- O celular obteve IP por DHCP, navegou e negociou `HE-MCS`. O usuário relatou cerca de 35 Mbps no Wi-Fi 6 do minipc, contra 100 a 200 Mbps no perfil anterior de Wi-Fi 5 em 5 GHz a 80 MHz. No próprio minipc, o Fast.com terminou em 580 Mbps de download pela Ethernet. [Fast.com](https://fast.com/)
- Alterei temporariamente o canal de 6 para 1, mantendo 20 MHz. Usei `hostapd_cli -p /run/minipc-wifi-test -i wlp3s0 chan_switch 5 2412 center_freq1=2412 bandwidth=20 ht he`. Sem `ht he`, a primeira troca apareceu como `20 MHz (no HT)` em `iw`, o que corrigi antes do teste do celular. No canal 1, o usuário mediu até 33 Mbps de download no Fast.com.
- Testei o canal 1 com `ht_capab=[HT40+]`. O `hostapd` registrou `20/40 MHz operation not permitted on channel pri=1 sec=5 based on overlapping BSSes` e iniciou a 20 MHz. Restaurei o canal 6 a 20 MHz. As unidades do AP, DHCP e NAT voltaram a ficar ativas.
- Wi-Fi 6 admite 80 MHz em 5 GHz. Em 2,4 GHz, a largura máxima é 40 MHz e a coexistência pode reduzi-la para 20 MHz, como neste teste. Em 5 GHz, `NO-IR` impede o AP de iniciar transmissões, incluindo os beacons. A AX210 anuncia suporte a HE em modo AP, mas o canal 149 foi bloqueado no teste com `hostapd`. A causa de o `wpa_supplicant` ter conseguido iniciar no mesmo canal ainda precisa ser explicada. [Larguras de canal](https://www.intel.com/content/www/us/en/support/articles/000005725/network-and-i-o/wireless-networking.html) · [Regras regulatórias do Linux](https://wireless.docs.kernel.org/en/latest/en/developers/regulatory/processing_rules.html)
- No pacote Ubuntu `2:2.10-21ubuntu0.4` instalado no minipc, `debian/config/wpasupplicant/linux` inclui `CONFIG_AP=y` e `CONFIG_IEEE80211AC=y` e omite `CONFIG_IEEE80211AX`. Já `debian/config/hostapd/linux` inclui `CONFIG_IEEE80211AX=y`. O código upstream 2.10 condiciona os elementos HE dos beacons à opção de compilação. Uma compilação separada do `wpa_supplicant` com essa opção ainda precisa ser testada em modo AP, em 5 GHz a 80 MHz. [Pacote-fonte do Ubuntu](https://archive.ubuntu.com/ubuntu/pool/main/w/wpa/wpa_2.10-21ubuntu0.4.debian.tar.xz) · [Código-fonte upstream 2.10](https://w1.fi/releases/wpa_supplicant-2.10.tar.gz)

## Dica do handoff para 5 GHz a 80 MHz

O procedimento veio de `~/Downloads/AX210-hostapd-handoff.md`.

1. Com o AP parado, coloque `wlp3s0` em modo `managed` e deixe a interface administrativamente ativa. Execute `iw dev wlp3s0 scan` e confirme `BR` no domínio global e no `phy0 (self-managed)`. Confira em `iw phy phy0 info` se os canais 149, 153, 157 e 161 estão liberados para formar o bloco de 80 MHz.
2. Mantenha `wlp3s0` ativa. Crie `wlap0` com `iw dev wlp3s0 interface add wlap0 type __ap` se estiver ausente e deixe a interface virtual fora do gerenciamento do NetworkManager durante o teste. Deixe o `hostapd` levantar `wlap0`. A tentativa anterior de levantar `wlap0` manualmente antes do `hostapd` terminou com `RTNETLINK answers: Device or resource busy`.
3. Inicie o `hostapd` em `wlap0` no canal 149 com os segmentos centrais de VHT e HE em 155. O teste usou o domínio `BR` que o firmware já aplicava. O procedimento completo está em [Ativar](#ativar). [Interfaces virtuais no Linux](https://wireless.docs.kernel.org/en/latest/en/users/documentation/iw/vif.html)

No início da retomada havia duas interfaces em modo `managed` e nenhuma transmitia, apesar de o `hostapd` antigo informar `state=ENABLED`. Parei as três unidades temporárias, confirmei `BR` após a varredura e reaproveitei `wlap0`. O AP iniciou no canal 149 com centro em 5775 MHz.

Usei o SSID, a senha e a sub-rede `10.42.0.0/24` do hotspot existente. Removi de `wlap0` o endereço `10.43.0.1/24` que sobrou do laboratório e movi o gateway, DHCP e as regras temporárias de encaminhamento para `wlap0`. O uplink continuou pela Ethernet `enp2s0`. Os três serviços ficaram ativos e o Mac detectou `ax=true` no canal 149.

O Galaxy recebeu `10.42.0.37` por DHCP, ficou autorizado com a flag `[HE]` e registrou **560 Mbps de download** no Fast.com. Durante o tráfego, `iw` mostrou 80 MHz, dois fluxos espaciais, TX PHY de 864,8 Mbps e RX PHY de 432,3 Mbps na perspectiva do AP. Os contadores de encaminhamento subiram nos dois sentidos. O teste mediu navegação pela internet. Throughput local por `iperf3` e reativação após reboot não foram medidos. [Fast.com](https://fast.com/)

Para voltar temporariamente a 2,4 GHz, desative o hotspot atual e use o procedimento da revisão `ba0c039`.

## WPA3-Personal exclusivo

Em 2026-12-13, migrei o hotspot de WPA2-Personal para WPA3-Personal exclusivo com SAE e proteção obrigatória de quadros de gerenciamento (PMF). A configuração ativa em `/run/minipc-wifi-test/hostapd.conf` usa `wpa=2` para RSN, `wpa_key_mgmt=SAE`, `ieee80211w=2`, `sae_pwe=2` e CCMP. O arquivo temporário tem permissão `0600`.

Após ajustar o arquivo ativo, enviei `SIGHUP` ao processo principal de `minipc-wifi-test.service` com `systemctl kill --kill-whom=main --signal=HUP minipc-wifi-test.service`. No hostapd 2.10, esse sinal relê o arquivo e `hostapd_cli reload` reaplica a configuração em memória. O `hostapd_cli get_config` retornou `key_mgmt=SAE`, as unidades de AP, DHCP e NAT ficaram ativas e o Mac detectou WPA3-Personal no canal 149.

## Ativar

Abra um terminal no mini-PC ou conecte por `ssh dev` pela Ethernet. Enquanto `wlp3s0` estiver dedicada à preparação do hotspot, o perfil `Goin reserva` fica indisponível. O procedimento pede a senha do hotspot com entrada oculta e cria a configuração em `/run`. O firmware precisa manter o domínio `BR` e autorizar os quatro canais do bloco de 80 MHz.

```bash
sudo bash <<'HOTSPOT'
set -euo pipefail

ap_ready() {
    /usr/sbin/hostapd_cli -p /run/minipc-wifi-test -i wlap0 status 2>/dev/null |
        awk -F= '$1 == "state" && $2 == "ENABLED" { active = 1 }
            $1 == "ieee80211ax" && $2 == "1" { ax = 1 }
            END { exit !(active && ax) }' &&
        /usr/sbin/hostapd_cli -p /run/minipc-wifi-test -i wlap0 get_config 2>/dev/null |
        grep -Eq '^key_mgmt=SAE[[:space:]]*$' &&
        grep -qx 'ieee80211w=2' /run/minipc-wifi-test/hostapd.conf &&
        iw dev wlap0 info | awk '
            $1 == "type" && $2 == "AP" { ap = 1 }
            /channel 149 \(5745 MHz\), width: 80 MHz, center1: 5775 MHz/ { channel = 1 }
            END { exit !(ap && channel) }'
}

if systemctl is-active --quiet minipc-wifi-test.service; then
    ap_ready || { echo 'Unidade ativa sem WPA3 exclusivo ou sem AP de 80 MHz. Use Desativar e tente de novo.' >&2; exit 1; }
    for unit in internet dhcp; do systemctl is-active "minipc-wifi-$unit.service"; done
    echo 'Hotspot já ativo no canal 149 a 80 MHz.'
    exit 0
fi
ip -4 route get 1.1.1.1 | awk '/ dev enp2s0 / { ok = 1 } END { exit !ok }'
test "$(sysctl -n net.ipv4.ip_forward)" = 1
iptables -w 5 -C FORWARD -j DOCKER-USER
iptables -w 5 -C INPUT -j ufw-before-input

if iw dev wlap0 info >/dev/null 2>&1; then
    ip -o link show dev wlap0 | awk '
        /<([^>]*,)?UP([,>])/ { up = 1 }
        END { if (up) print "wlap0 já está ativa." > "/dev/stderr"; exit up }
    '
fi

IFS= read -r -s -p 'Senha do hotspot (8 a 63 bytes): ' passphrase < /dev/tty
printf '\n' > /dev/tty
passphrase_bytes=$(printf '%s' "$passphrase" | wc -c)
if (( passphrase_bytes < 8 || passphrase_bytes > 63 )); then
    echo 'A senha precisa ter de 8 a 63 bytes.' >&2
    exit 1
fi

created_wlap0=0
rollback() {
    systemctl stop minipc-wifi-test.service 2>/dev/null || true
    rm -f /run/minipc-wifi-test/hostapd.conf
    if (( created_wlap0 )); then
        iw dev wlap0 del
    fi
    nmcli device set wlp3s0 managed yes
}
trap rollback EXIT

nmcli device set wlp3s0 managed no
if iw dev wlp3s0 info | grep -Eq '^[[:space:]]*type AP$'; then
    ip link set wlp3s0 down
    iw dev wlp3s0 set type managed
fi
ip link set wlp3s0 up

timeout 25 iw dev wlp3s0 scan >/dev/null
phy=$(iw dev wlp3s0 info | awk '$1 == "wiphy" { print "phy" $2 }')
iw reg get | awk '/^country / { if ($2 != "BR:") wrong = 1; ++seen } END { exit (wrong || seen < 2) }'
iw phy "$phy" info | awk '
    $2 ~ /^(5745|5765|5785|5805)\.0$/ && !/no IR|disabled|radar detection|no 80 MHz/ { ++allowed }
    END { if (allowed != 4) print "O driver não liberou o bloco do canal 149." > "/dev/stderr"; exit allowed != 4 }
'
if ! iw dev wlap0 info >/dev/null 2>&1; then
    iw dev wlp3s0 interface add wlap0 type __ap
    created_wlap0=1
    udevadm settle --timeout=5
fi
nmcli device set wlap0 managed no

umask 077
install -d -m 0700 /run/minipc-wifi-test
cat > /run/minipc-wifi-test/hostapd.conf <<CONF
interface=wlap0
driver=nl80211
ctrl_interface=/run/minipc-wifi-test
ssid=MiniPC-5G-Test
hw_mode=a
channel=149
wmm_enabled=1
ieee80211n=1
ht_capab=[HT40+]
ieee80211ac=1
vht_oper_chwidth=1
vht_oper_centr_freq_seg0_idx=155
ieee80211ax=1
he_oper_chwidth=1
he_oper_centr_freq_seg0_idx=155
auth_algs=1
wpa=2
wpa_key_mgmt=SAE
ieee80211w=2
sae_pwe=2
rsn_pairwise=CCMP
wpa_passphrase=$passphrase
CONF
unset passphrase

systemd-run --collect --unit=minipc-wifi-test --property=Type=exec \
    --property=RuntimeDirectory=minipc-wifi-test --property=RuntimeDirectoryMode=0700 \
    --property='ExecStartPre=/usr/sbin/ip -4 address replace 10.42.0.1/24 dev wlap0' \
    --property='ExecStopPost=-/usr/sbin/ip -4 address del 10.42.0.1/24 dev wlap0' \
    /usr/sbin/hostapd /run/minipc-wifi-test/hostapd.conf

for attempt in {1..15}; do
    if ap_ready; then break; fi
    sleep 1
done
ap_ready

systemd-run --collect --expand-environment=no --unit=minipc-wifi-internet \
    --property=Type=notify --property=NotifyAccess=all --property=TimeoutStartSec=35s \
    --property=BindsTo=minipc-wifi-test.service --property=After=minipc-wifi-test.service \
    /bin/bash -c "$(cat <<'RULES'
set -euo pipefail
chain=MINIPC_WIFI_TEST
nat=(-s 10.42.0.0/24 -o enp2s0 -m comment --comment minipc-wifi-test -j MASQUERADE)
ipt() { /usr/sbin/iptables -w 5 "$@"; }
ipt -N "$chain"
cleanup() {
    ipt -t nat -D POSTROUTING "${nat[@]}" 2>/dev/null || true
    ipt -D DOCKER-USER -j "$chain" 2>/dev/null || true
    ipt -F "$chain"
    ipt -X "$chain"
}
trap cleanup EXIT
trap 'exit 0' TERM INT
for network in 10.0.0.0/8 100.64.0.0/10 169.254.0.0/16 172.16.0.0/12 192.168.0.0/16; do
    ipt -A "$chain" -i wlap0 -o enp2s0 -s 10.42.0.0/24 -d "$network" -j DROP
done
ipt -A "$chain" -i wlap0 -o enp2s0 -s 10.42.0.0/24 -m conntrack --ctstate NEW,ESTABLISHED,RELATED -j ACCEPT
ipt -A "$chain" -i enp2s0 -o wlap0 -d 10.42.0.0/24 -m conntrack --ctstate ESTABLISHED,RELATED -j ACCEPT
ipt -I DOCKER-USER 1 -j "$chain"
ipt -t nat -I POSTROUTING 1 "${nat[@]}"
systemd-notify --ready
sleep infinity &
wait $!
RULES
)"

systemd-run --collect --unit=minipc-wifi-dhcp --property=Type=exec \
    --property=BindsTo=minipc-wifi-test.service --property=After=minipc-wifi-test.service \
    --property=RuntimeDirectory=minipc-wifi-dhcp \
    --property='ExecStartPre=/usr/sbin/iptables -w 5 -I ufw-before-input 1 -i wlap0 -p udp --sport 68 --dport 67 -m comment --comment minipc-wifi-dhcp -j ACCEPT' \
    --property='ExecStopPost=-/usr/sbin/iptables -w 5 -D ufw-before-input -i wlap0 -p udp --sport 68 --dport 67 -m comment --comment minipc-wifi-dhcp -j ACCEPT' \
    /usr/sbin/dnsmasq --keep-in-foreground --conf-file=/dev/null --port=0 \
    --interface=wlap0 --except-interface=lo --bind-interfaces --dhcp-authoritative \
    --dhcp-range=10.42.0.20,10.42.0.120,255.255.255.0,12h \
    --dhcp-option=option:router,10.42.0.1 --dhcp-option=option:dns-server,1.1.1.1,1.0.0.1 \
    --dhcp-leasefile=/run/minipc-wifi-dhcp/leases

for unit in test internet dhcp; do
    systemctl is-active "minipc-wifi-$unit.service"
done
trap - EXIT
HOTSPOT
```

No Galaxy, conecte a `MiniPC-5G-Test`. Se o perfil tiver o IP fixo do teste anterior, abra a engrenagem da rede e salve **Configurações de IP** como **DHCP**.

## Verificar

```bash
systemctl is-active minipc-wifi-test.service minipc-wifi-internet.service minipc-wifi-dhcp.service
sudo hostapd_cli -p /run/minipc-wifi-test -i wlap0 status | grep -E '^(state|freq|channel|ieee80211ax)='
sudo hostapd_cli -p /run/minipc-wifi-test -i wlap0 get_config | grep '^key_mgmt='
sudo grep '^ieee80211w=' /run/minipc-wifi-test/hostapd.conf
iw dev wlap0 info
ip -br -4 addr show dev wlap0
sudo iw dev wlap0 station dump | grep -E 'bitrate:|authorized:'
journalctl -b -u minipc-wifi-dhcp.service --no-pager -g 'DHCPACK'
sudo iptables -w 5 -nvL MINIPC_WIFI_TEST
```

Os três serviços devem aparecer como `active`. Confira `state=ENABLED`, `key_mgmt=SAE`, `ieee80211w=2`, `ieee80211ax=1`, `channel 149` e `width: 80 MHz`. Em um cliente Wi-Fi 6 conectado e trocando tráfego, procure `HE-MCS`. Confira `DHCPACK` após o cliente obter IP e os contadores nas duas regras `ACCEPT` após abrir um site.

## Clientes conectados

No minipc, execute o [script do repositório](../../../scripts/minipc-wifi-clientes.py).

```bash
sudo /Projects/claude_code/scripts/minipc-wifi-clientes.py
```

O script encontra as interfaces em modo AP e lista as estações conectadas com MAC e sinal. O IPv4 e o nome são exibidos quando há uma concessão válida em `/run/minipc-wifi-dhcp/leases`. `sudo` permite ler esse arquivo. Para ver detalhes do enlace, use `sudo iw dev wlap0 station dump`.

O painel `https://minipc.joaogabriel.org/` mostra o SSID, a banda, o canal e os clientes. Pela LAN do Xiaomi, o Caddy local serve a consulta em `/api/wifi`. Pelo túnel público, use **Entrar com Cloudflare Access para ver o Wi-Fi** com a conta do proprietário. O conector valida o JWT do Access antes de encaminhar essa rota. `minipc-wifi-status.timer` atualiza `/var/lib/minipc-wifi-status/wifi.json` no host a cada 15 segundos. A instalação está no [README do painel](../../../deploy/rede-domestica/README.md#wi-fi-e-clientes-conectados).

## Desativar

Parar a unidade do AP também encerra DHCP e NAT e remove as regras temporárias. Depois, remova a interface virtual dedicada ao hotspot e devolva `wlp3s0` ao NetworkManager.

```bash
if systemctl is-active --quiet minipc-wifi-test.service; then
    sudo systemctl stop minipc-wifi-test.service
fi
if iw dev wlap0 info >/dev/null 2>&1; then
    sudo iw dev wlap0 del
fi
sudo nmcli device set wlp3s0 managed yes
nmcli -f DEVICE,TYPE,STATE,CONNECTION device status
```

O NetworkManager volta a poder usar `Goin reserva` quando a rede estiver disponível.

## 2,4 GHz e 5 GHz simultâneos

O minipc tem um rádio Wi-Fi, a AX210 (`phy0`). Na combinação que admite modo AP, `iw phy phy0 info` informa `#{ AP, P2P-client, P2P-GO } <= 1` e `#channels <= 1`. A `wlap0` compartilha o rádio da `wlp3s0`. Para manter um AP em 2,4 GHz e outro em 5 GHz ao mesmo tempo, é preciso um segundo rádio com suporte a modo AP Wi-Fi 6 na banda correspondente. [Combinações de interfaces no kernel](https://www.kernel.org/doc/html/latest/driver-api/80211/cfg80211.html#c.ieee80211_iface_combination)

## Links

- Pai: [[MOC-Areas]]
- Relacionadas: [[roteadores]], [[acesso-remoto-cloudflare]], [[ssh-keychain]]
