---
title: Hotspot Wi-Fi no mini-PC
aliases: [hotspot minipc, MiniPC-5G-Test, Wi-Fi do mini-PC]
tags: [rede-domestica, minipc, wifi, hotspot, dhcp]
status: active
created: 2026-12-13
updated: 2026-12-13
---
# Hotspot Wi-Fi no mini-PC

A rede `MiniPC-5G-Test` usa a Intel AX210 em `wlp3s0`, com WPA2, 5 GHz, canal 149 e 80 MHz. O gateway é `10.42.0.1/24` e a internet sai pela Ethernet `enp2s0`. O DHCP entrega endereços de `10.42.0.20` a `10.42.0.120` e anuncia `1.1.1.1` e `1.0.0.1` como DNS. As três unidades do systemd são temporárias. Após reiniciar, use o procedimento de ativação novamente.

## Ativar

Abra um terminal no mini-PC ou conecte por `ssh dev` pela Ethernet. Enquanto `wlp3s0` estiver em modo AP, o perfil `Goin reserva` fica indisponível. O procedimento pede a senha WPA2 com entrada oculta e cria a configuração em `/run`.

```bash
sudo bash <<'HOTSPOT'
set -euo pipefail

if systemctl is-active --quiet minipc-wifi-test.service; then
    echo 'Hotspot já ativo. Confira as três unidades na seção Verificar.'
    exit 0
fi
ip -4 route get 1.1.1.1 | awk '/ dev enp2s0 / { ok = 1 } END { exit !ok }'
test "$(sysctl -n net.ipv4.ip_forward)" = 1
iptables -w 5 -C FORWARD -j DOCKER-USER
iptables -w 5 -C INPUT -j ufw-before-input

IFS= read -r -s -p 'Senha WPA2 do hotspot (8 a 63 caracteres): ' passphrase < /dev/tty
printf '\n' > /dev/tty
psk=$(wpa_passphrase MiniPC-5G-Test <<< "$passphrase" |
    sed -nE 's/^[[:space:]]*psk=([[:xdigit:]]{64})$/\1/p')
unset passphrase
[[ "$psk" =~ ^[[:xdigit:]]{64}$ ]]

rollback() {
    systemctl stop minipc-wifi-test.service 2>/dev/null || true
    rm -f /run/minipc-wifi-test/wpa_supplicant.conf
    nmcli device set wlp3s0 managed yes
}
trap rollback EXIT

nmcli device set wlp3s0 managed no
if iw dev wlp3s0 info | grep -Eq '^[[:space:]]*type AP$'; then
    ip link set wlp3s0 down
    iw dev wlp3s0 set type managed
fi
ip link set wlp3s0 up

phy=$(iw dev wlp3s0 info | awk '$1 == "wiphy" { print "phy" $2 }')
channels_allowed() {
    iw phy "$phy" info | awk '
        $2 ~ /^(5745|5765|5785|5805)\.0$/ && !/no IR|disabled|radar detection/ { ++allowed }
        END { exit allowed != 4 }
    '
}
if ! channels_allowed; then
    iw dev wlp3s0 scan passive >/dev/null
    channels_allowed || { echo 'O driver não liberou o bloco do canal 149.' >&2; exit 1; }
fi

umask 077
install -d -m 0700 /run/minipc-wifi-test
cat > /run/minipc-wifi-test/wpa_supplicant.conf <<CONF
ctrl_interface=/run/minipc-wifi-test
ap_scan=1
country=BR
network={
    ssid="MiniPC-5G-Test"
    mode=2
    frequency=5745
    key_mgmt=WPA-PSK
    proto=RSN
    pairwise=CCMP
    psk=$psk
    ht40=1
    max_oper_chwidth=1
    vht_center_freq1=5775
}
CONF
unset psk

systemd-run --collect --unit=minipc-wifi-test --property=Type=exec \
    --property=RuntimeDirectory=minipc-wifi-test --property=RuntimeDirectoryMode=0700 \
    --property='ExecStartPre=/usr/sbin/ip -4 address replace 10.42.0.1/24 dev wlp3s0' \
    --property='ExecStopPost=-/usr/sbin/ip -4 address del 10.42.0.1/24 dev wlp3s0' \
    /usr/sbin/wpa_supplicant -D nl80211 -i wlp3s0 -c /run/minipc-wifi-test/wpa_supplicant.conf -d

for attempt in {1..10}; do
    if iw dev wlp3s0 info | grep -Fq 'ssid MiniPC-5G-Test'; then break; fi
    sleep 1
done
iw dev wlp3s0 info | grep -F 'ssid MiniPC-5G-Test'

systemd-run --collect --expand-environment=no --unit=minipc-wifi-internet \
    --property=Type=notify --property=NotifyAccess=all \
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
    ipt -A "$chain" -i wlp3s0 -o enp2s0 -s 10.42.0.0/24 -d "$network" -j DROP
done
ipt -A "$chain" -i wlp3s0 -o enp2s0 -s 10.42.0.0/24 -m conntrack --ctstate NEW,ESTABLISHED,RELATED -j ACCEPT
ipt -A "$chain" -i enp2s0 -o wlp3s0 -d 10.42.0.0/24 -m conntrack --ctstate ESTABLISHED,RELATED -j ACCEPT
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
    --property='ExecStartPre=/usr/sbin/iptables -w 5 -I ufw-before-input 1 -i wlp3s0 -p udp --sport 68 --dport 67 -m comment --comment minipc-wifi-dhcp -j ACCEPT' \
    --property='ExecStopPost=-/usr/sbin/iptables -w 5 -D ufw-before-input -i wlp3s0 -p udp --sport 68 --dport 67 -m comment --comment minipc-wifi-dhcp -j ACCEPT' \
    /usr/sbin/dnsmasq --keep-in-foreground --conf-file=/dev/null --port=0 \
    --interface=wlp3s0 --except-interface=lo --bind-interfaces --dhcp-authoritative \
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
iw dev wlp3s0 info
ip -br -4 addr show dev wlp3s0
journalctl -b -u minipc-wifi-dhcp.service --no-pager -g 'DHCPACK'
sudo iptables -w 5 -nvL MINIPC_WIFI_TEST
```

Os três serviços devem aparecer como `active`. Procure `channel 149` e `width: 80 MHz` na interface, `DHCPACK` após o celular conectar e contadores nas duas regras `ACCEPT` após abrir um site. O teste de 2026-12-13 confirmou uma concessão DHCP e tráfego IPv4 nos dois sentidos.

O `wpa_supplicant` instalado anuncia Wi-Fi 5 nesta rede. O `hostapd` anunciou Wi-Fi 6 no canal 6 de 2,4 GHz em outro teste. Wi-Fi 6 em 5 GHz a 80 MHz ainda precisa de validação.

## Desativar

Parar a unidade do AP também encerra DHCP e NAT e remove as regras temporárias. O comando de remoção do endereço cobre a sessão original de teste, na qual o IP foi adicionado manualmente.

```bash
if systemctl is-active --quiet minipc-wifi-test.service; then
    sudo systemctl stop minipc-wifi-test.service
fi
if ip -o -4 addr show dev wlp3s0 | awk '$4 == "10.42.0.1/24" { ok = 1 } END { exit !ok }'; then
    sudo ip -4 address del 10.42.0.1/24 dev wlp3s0
fi
if iw dev wlp3s0 info | grep -Eq '^[[:space:]]*type AP$'; then
    sudo ip link set wlp3s0 down
    sudo iw dev wlp3s0 set type managed
fi
sudo nmcli device set wlp3s0 managed yes
nmcli -f DEVICE,TYPE,STATE,CONNECTION device status
```

O NetworkManager volta a poder usar `Goin reserva` quando a rede estiver disponível.

## Links

- Pai: [[MOC-Areas]]
- Relacionadas: [[roteadores]], [[acesso-remoto-cloudflare]], [[ssh-keychain]]
