---
title: Acesso remoto à rede de casa com Cloudflare Zero Trust
aliases: [VPN de casa, SSH remoto no mini-PC, WARP para a rede doméstica]
tags: [rede-domestica, cloudflare, vpn, ssh]
status: active
created: 2026-12-05
updated: 2026-12-05
---
# Acesso remoto à rede de casa com Cloudflare Zero Trust

Use o Cloudflare One Client (WARP) no Mac e uma rota privada pelo túnel `bufunfa` para acessar a LAN do Xiaomi (`192.168.31.0/24`) sem encaminhar portas no roteador. O conector `bufunfa-frontend-cloudflared-1` já roda no mini-PC, com IP Ethernet reservado em `192.168.31.147`. Consulte os logs com `docker compose --profile tunnel logs cloudflared` em `/Projects/bufunfa/frontend`. [Guia da Cloudflare](https://developers.cloudflare.com/cloudflare-one/setup/replace-vpn/device-to-network/)

## Configuração

1. **Prepare a organização.** Na conta Cloudflare do túnel `bufunfa`, configure o Zero Trust e anote o **Team name**. Em **Team & Resources → Devices → Device profiles → Management → Device enrollment permissions**, crie uma política **Allow** para seu e-mail exato. Use o provedor de login configurado ou habilite **One-time PIN**. [Configuração inicial](https://developers.cloudflare.com/cloudflare-one/setup/) · [Cadastro de dispositivos](https://developers.cloudflare.com/cloudflare-one/team-and-resources/devices/cloudflare-one-client/deployment/device-enrollment/)
2. **Restrinja o acesso à LAN.** Em **Traffic controls → Traffic settings**, habilite o proxy do Gateway para **TCP**. Em **Traffic controls → Firewall policies → Network**, crie uma política **Allow** com `User Email` igual ao seu e-mail e `Destination IP` em `192.168.31.0/24`. Logo abaixo, coloque uma política **Block** para o mesmo destino. [Políticas de rede](https://developers.cloudflare.com/cloudflare-one/traffic-controls/network-policies/)
3. **Adicione a rota privada.** Em **Networking → Routes → Create route → Tunnel CIDR**, selecione `bufunfa` e cadastre `192.168.31.0/24` na rede virtual `default`. [Rotas CIDR](https://developers.cloudflare.com/cloudflare-one/networks/routes/add-routes/)
4. **Configure o Split Tunnel.** Em **Team & Resources → Devices → Device profiles → General profiles**, abra o perfil aplicado ao Mac. Use **Traffic and DNS**. Em **Split Tunnels**, escolha **Include IPs and Domains** e adicione `192.168.31.0/24`, `<team-name>.cloudflareaccess.com` e o domínio do provedor de login, se aplicável. O WARP exclui IPs privados por padrão. [Split Tunnels](https://developers.cloudflare.com/cloudflare-one/team-and-resources/devices/cloudflare-one-client/configure/route-traffic/split-tunnels/)
5. **Conecte o Mac.** Instale o **Cloudflare One Client**, faça login no Zero Trust com o **Team name** e ative a conexão. [Instalação no Mac](https://developers.cloudflare.com/cloudflare-one/team-and-resources/devices/cloudflare-one-client/deployment/manual-deployment/)

## Teste de fora de casa

Conecte o Mac ao hotspot do celular, ative o WARP e teste o SSH pelo IP.

```sh
ssh gabriel@192.168.31.147
```

Abra também `http://192.168.31.1/` para testar o painel do Xiaomi pela rota privada. Para usar `ssh dev` sem depender do DNS local, configure `HostName 192.168.31.147` no bloco `Host dev` em `~/.ssh/config`.

Em 2026-12-05, o SSH pelo IP e o conector do túnel `bufunfa` foram verificados na LAN. O teste pelo hotspot ainda precisa ser confirmado.

## Links

- Pai: [[MOC-Areas]]
- Relacionadas: [[redmi-ax5400]], [[roteadores]], [[tunel-cloudflare]], [[financeiro2]], [[ssh-keychain]]
