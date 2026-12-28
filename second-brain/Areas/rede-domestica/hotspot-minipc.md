---
title: Hotspot Wi-Fi no mini-PC
aliases: [hotspot minipc, MiniPC-5G-Test, Wi-Fi do mini-PC]
tags: [rede-domestica, minipc, wifi, hotspot, dhcp]
status: active
created: 2026-12-13
updated: 2026-12-28
---
# Wi-Fi no mini-PC

## Modo cliente desde 2026-12-27

Desativei o hotspot e seu início automático com `sudo systemctl disable --now minipc-wifi-test.service`. O DHCP e o NAT do hotspot pararam. A interface virtual `wlap0` ainda estava inativa com o IP `10.42.0.1/24`. Removi essa interface com `sudo iw dev wlap0 del`.

O NetworkManager voltou a gerenciar `wlp3s0`. A varredura encontrou `JOAOGABRIEL2`, `JOAO GABRIEL` e `GO IN 5G`. Naquele dia, a Ethernet manteve a rota padrão pelo IP local `192.168.31.147`. O painel público confirmou o hotspot desativado.

O perfil `Auto JOAOGABRIEL2` passou a conectar automaticamente. Em 2026-12-28, o cabo passou para o Goin e a interface `wlp3s0` manteve o IP `192.168.31.147` na rede Xiaomi. A [nota dos roteadores](roteadores.md) descreve as duas conexões e os testes de velocidade.

Para escolher uma rede, abra o menu de redes do Linux Mint ou execute `nmcli device wifi list ifname wlp3s0`. Para conectar ao perfil salvo de `JOAOGABRIEL2`, use `nmcli connection up "Auto JOAOGABRIEL2" ifname wlp3s0`. Verifique o enlace com `iw dev wlp3s0 link`.

## Configuração do hotspot quando ativado

A rede `MiniPC-5G-Test` usa `hostapd` e a Intel AX210 na interface virtual `wlap0`, com WPA3-Personal exclusivo e Wi-Fi 6 (802.11ax). O perfil principal usa 5 GHz no canal 149 a 80 MHz. Se o driver bloquear esse bloco após a varredura, o hotspot usa 2,4 GHz no canal 6 a 20 MHz. A interface original `wlp3s0` fica administrativamente ativa em modo cliente para a varredura regulatória. O SSID e a senha foram mantidos na migração para WPA3. O gateway é `10.42.0.1/24` e a internet sai pela Ethernet `enp2s0`. O DHCP entrega endereços de `10.42.0.20` a `10.42.0.120` e anuncia `1.1.1.1` e `1.0.0.1` como DNS. O systemd inicia o AP e o DHCP no boot, mesmo sem Ethernet. Para acesso direto, conecte-se ao hotspot e use `ssh gabriel@10.42.0.1`. O NAT pela Ethernet é opcional para o acesso local.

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

```sh
sudo systemctl enable --now minipc-wifi-test.service
```

O AP e o DHCP sobem após o NetworkManager e o firewall. A unidade de NAT aguarda o Docker e encaminha somente pela interface `enp2s0`. O perfil `Goin reserva` fica indisponível enquanto o hotspot usa a AX210.

### Instalação no minipc

Os arquivos de implantação estão em [deploy/rede-domestica/minipc](../../../deploy/rede-domestica/minipc/). Guarde o perfil WPA3 de 5 GHz em `/etc/minipc-wifi/hostapd.conf`, com proprietário `root:root`, modo `0600` e diretório `0700`. A senha fica no minipc. A cada início, o serviço prepara a configuração em `/run/minipc-wifi-test/hostapd.conf`. Na migração de serviços temporários, salve o perfil ativo antes de parar o AP, pois o systemd apaga o diretório temporário. A configuração anterior está descrita na revisão `7af6546` desta nota.

Execute no checkout `/Projects/claude_code` do minipc.

```sh
sudo install -D -o root -g root -m 0755 deploy/rede-domestica/minipc/minipc-wifi.sh /usr/local/libexec/minipc-wifi.sh
sudo install -o root -g root -m 0644 deploy/rede-domestica/minipc/minipc-wifi-test.service \
  deploy/rede-domestica/minipc/minipc-wifi-dhcp.service \
  deploy/rede-domestica/minipc/minipc-wifi-internet.service /etc/systemd/system/
sudo systemd-analyze verify /etc/systemd/system/minipc-wifi-{test,dhcp,internet}.service
sudo systemctl daemon-reload
sudo systemctl enable --now minipc-wifi-test.service
```

No Galaxy, conecte a `MiniPC-5G-Test`. Se o perfil tiver o IP fixo do teste anterior, abra a engrenagem da rede e salve **Configurações de IP** como **DHCP**.

## Verificar

```bash
systemctl is-enabled minipc-wifi-test.service
systemctl is-active minipc-wifi-test.service minipc-wifi-dhcp.service minipc-wifi-internet.service
sudo hostapd_cli -p /run/minipc-wifi-test -i wlap0 status | grep -E '^(state|freq|channel|ieee80211ax)='
sudo hostapd_cli -p /run/minipc-wifi-test -i wlap0 get_config | grep '^key_mgmt='
sudo grep '^ieee80211w=' /run/minipc-wifi-test/hostapd.conf
iw dev wlap0 info
ip -br -4 addr show dev wlap0
sudo iw dev wlap0 station dump | grep -E 'bitrate:|authorized:'
journalctl -b -u minipc-wifi-dhcp.service --no-pager -g 'DHCPACK'
sudo iptables -w 5 -nvL MINIPC_WIFI_TEST
```

O AP deve aparecer como `enabled` e `active`, e o DHCP como `active`. Confira `state=ENABLED`, `key_mgmt=SAE`, `ieee80211w=2` e `ieee80211ax=1`. O `iw` indica canal 149 a 80 MHz ou canal 6 a 20 MHz. Para validar o acesso local, confira o `DHCPACK` e conecte por SSH a `10.42.0.1` de um cliente do hotspot. Com Ethernet, confira o serviço de NAT e os contadores nas duas regras `ACCEPT` após abrir um site.

## Clientes conectados

No minipc, execute o [script do repositório](../../../scripts/minipc-wifi-clientes.py).

```bash
sudo /Projects/claude_code/scripts/minipc-wifi-clientes.py
```

O script encontra as interfaces em modo AP e lista as estações conectadas com MAC e sinal. O IPv4 e o nome são exibidos quando há uma concessão válida em `/run/minipc-wifi-dhcp/leases`. `sudo` permite ler esse arquivo. Para ver detalhes do enlace, use `sudo iw dev wlap0 station dump`.

O painel `https://minipc.joaogabriel.org/` mostra o SSID, a banda, o canal e a lista de clientes com nome, IP, MAC e sinal. A rota `/api/wifi` está disponível sem login pela LAN do Xiaomi e pela internet. `minipc-wifi-status.timer` atualiza `/var/lib/minipc-wifi-status/wifi.json` no host a cada 15 segundos. A instalação está no [README do painel](../../../deploy/rede-domestica/README.md#wi-fi-e-clientes-conectados).

## Desativar

Para parar o hotspot e desativar o início automático, execute no mini-PC.

```sh
sudo systemctl disable --now minipc-wifi-test.service
```

Para pausar até o próximo boot, use `sudo systemctl stop minipc-wifi-test.service`. O systemd encerra DHCP e NAT, remove as regras temporárias e devolve `wlp3s0` ao NetworkManager. O perfil `Goin reserva` volta a poder conectar quando a rede estiver disponível.

## 2,4 GHz e 5 GHz simultâneos

O minipc tem um rádio Wi-Fi, a AX210 (`phy0`). Na combinação que admite modo AP, `iw phy phy0 info` informa `#{ AP, P2P-client, P2P-GO } <= 1` e `#channels <= 1`. A `wlap0` compartilha o rádio da `wlp3s0`. Para manter um AP em 2,4 GHz e outro em 5 GHz ao mesmo tempo, é preciso um segundo rádio com suporte a modo AP Wi-Fi 6 na banda correspondente. [Combinações de interfaces no kernel](https://www.kernel.org/doc/html/latest/driver-api/80211/cfg80211.html#c.ieee80211_iface_combination)

## Links

- Pai: [[MOC-Areas]]
- Relacionadas: [[roteadores]], [[acesso-remoto-cloudflare]], [[ssh-keychain]]
