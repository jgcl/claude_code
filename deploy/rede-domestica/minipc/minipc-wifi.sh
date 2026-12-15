#!/bin/bash
set -euo pipefail

runtime=/run/minipc-wifi-test
config=/etc/minipc-wifi/hostapd.conf
chain=MINIPC_WIFI_TEST
nat=(-s 10.42.0.0/24 -o enp2s0 -m comment --comment minipc-wifi-test -j MASQUERADE)

prepare_ap() {
    local phy
    phy=$(iw dev wlp3s0 info | awk '$1 == "wiphy" { print "phy" $2 }')
    test -n "$phy"
    if iw dev wlap0 info >/dev/null 2>&1; then
        printf '%s\n' 'A interface wlap0 já existe.' >&2
        return 1
    fi

    touch "$runtime/wlp3s0"
    nmcli device set wlp3s0 managed no
    ip link set wlp3s0 up
    iw reg set BR
    if ! timeout 15 iw dev wlp3s0 scan >/dev/null; then
        sleep 2
        timeout 15 iw dev wlp3s0 scan >/dev/null
    fi

    umask 077
    if iw phy "$phy" info | awk '
        $2 ~ /^(5745|5765|5785|5805)\.0$/ && !/no IR|disabled|radar detection|no 80 MHz/ { ++allowed }
        END { exit allowed != 4 }
    '; then
        install -m 0600 "$config" "$runtime/hostapd.conf"
    else
        printf '%s\n' 'Canal 149 indisponível. Iniciando o hotspot no canal 6 a 20 MHz.'
        sed -e 's/^hw_mode=a$/hw_mode=g/' -e 's/^channel=149$/channel=6/' \
            -e '/^ht_capab=/d' -e '/^ieee80211ac=/d' -e '/^vht_oper_/d' \
            -e '/^he_oper_/d' "$config" > "$runtime/hostapd.conf"
    fi

    iw dev wlp3s0 interface add wlap0 type __ap
    touch "$runtime/wlap0"
    udevadm settle --timeout=5
    nmcli device set wlap0 managed no
    ip -4 address replace 10.42.0.1/24 dev wlap0
}

ready_ap() {
    local attempt
    for attempt in {1..15}; do
        if hostapd_cli -p "$runtime" -i wlap0 status 2>/dev/null |
            awk -F= '$1 == "state" && $2 == "ENABLED" { up = 1 }
                $1 == "ieee80211ax" && $2 == "1" { ax = 1 }
                END { exit !(up && ax) }' &&
            hostapd_cli -p "$runtime" -i wlap0 get_config 2>/dev/null |
                grep -Eq '^key_mgmt=SAE[[:space:]]*$' &&
            grep -qx 'ieee80211w=2' "$runtime/hostapd.conf" &&
            iw dev wlap0 info | awk '
                $1 == "type" && $2 == "AP" { ap = 1 }
                /channel 149 \(5745 MHz\), width: 80 MHz|channel 6 \(2437 MHz\), width: 20 MHz/ { channel = 1 }
                END { exit !(ap && channel) }'; then
            return 0
        fi
        sleep 1
    done
    printf '%s\n' 'O hotspot não ficou pronto com Wi-Fi 6 e WPA3.' >&2
    return 1
}

cleanup_ap() {
    if [[ -e "$runtime/wlap0" ]] && iw dev wlap0 info >/dev/null 2>&1; then
        iw dev wlap0 del
    fi
    if [[ -e "$runtime/wlp3s0" ]]; then
        nmcli device set wlp3s0 managed yes
    fi
}

ipt() {
    iptables -w 5 "$@"
}

stop_nat() {
    ipt -t nat -D POSTROUTING "${nat[@]}" 2>/dev/null || true
    ipt -D DOCKER-USER -j "$chain" 2>/dev/null || true
    if ipt -S "$chain" >/dev/null 2>&1; then
        ipt -F "$chain"
        ipt -X "$chain"
    fi
}

start_nat() {
    local network
    test "$(sysctl -n net.ipv4.ip_forward)" = 1
    ipt -C FORWARD -j DOCKER-USER
    ipt -N "$chain"
    trap stop_nat EXIT
    for network in 10.0.0.0/8 100.64.0.0/10 169.254.0.0/16 172.16.0.0/12 192.168.0.0/16; do
        ipt -A "$chain" -i wlap0 -o enp2s0 -s 10.42.0.0/24 -d "$network" -j DROP
    done
    ipt -A "$chain" -i wlap0 -o enp2s0 -s 10.42.0.0/24 -m conntrack --ctstate NEW,ESTABLISHED,RELATED -j ACCEPT
    ipt -A "$chain" -i enp2s0 -o wlap0 -d 10.42.0.0/24 -m conntrack --ctstate ESTABLISHED,RELATED -j ACCEPT
    ipt -I DOCKER-USER 1 -j "$chain"
    ipt -t nat -I POSTROUTING 1 "${nat[@]}"
    trap - EXIT
}

case "${1:-}" in
    prepare) prepare_ap ;;
    ready) ready_ap ;;
    cleanup) cleanup_ap ;;
    start-nat) start_nat ;;
    stop-nat) stop_nat ;;
    *) printf 'Operação inválida: %s\n' "${1:-}" >&2; exit 2 ;;
esac
