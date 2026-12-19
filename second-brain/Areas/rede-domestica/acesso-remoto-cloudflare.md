---
title: Acesso remoto à rede de casa com Cloudflare Zero Trust
aliases: [VPN de casa, SSH remoto no mini-PC, WARP para a rede doméstica]
tags: [rede-domestica, cloudflare, vpn, ssh]
status: active
created: 2026-12-05
updated: 2026-12-19
---
# Acesso remoto à rede de casa com Cloudflare Zero Trust

O túnel `rede-domestica` encaminha a rota privada `192.168.31.0/24` para a LAN do Xiaomi. O conector `rede-domestica-cloudflared-1` roda no mini-PC (`192.168.31.147`) e o time do Cloudflare One Client (WARP) é `jgcl88`, no domínio `jgcl88.cloudflareaccess.com`. [Guia da Cloudflare](https://developers.cloudflare.com/cloudflare-one/setup/replace-vpn/device-to-network/)

## Conector no mini-PC

A rota fica em **Networking → Routes**, na rede virtual `default`. O Compose do conector fica em `/Projects/claude_code/deploy/rede-domestica/docker-compose.yml` e lê o token de `~/.config/cloudflared/rede-domestica/token`, em um diretório protegido com permissão `0700`. [Rotas CIDR](https://developers.cloudflare.com/cloudflare-one/networks/routes/add-routes/)

```sh
cd /Projects/claude_code
docker compose -f deploy/rede-domestica/docker-compose.yml up -d
docker compose -f deploy/rede-domestica/docker-compose.yml logs cloudflared
```

## Perfil WARP

1. No **Cloudflare One Client**, faça login no time `jgcl88`. A política de cadastro fica em **Team & Resources → Devices → Device profiles → Management → Device enrollment permissions**. [Cadastro de dispositivos](https://developers.cloudflare.com/cloudflare-one/team-and-resources/devices/cloudflare-one-client/deployment/device-enrollment/)
2. Em **Team & Resources → Devices → Device profiles → General profiles**, abra o perfil aplicado ao Mac. Use **Traffic and DNS**. Em **Split Tunnels**, use **Include IPs and Domains** para incluir `192.168.31.0/24`, `jgcl88.cloudflareaccess.com` e o domínio do provedor de login, se aplicável. Em um perfil **Exclude** já em uso, preserve as demais exclusões e retire apenas `192.168.31.0/24` da faixa que a contém. [Split Tunnels](https://developers.cloudflare.com/cloudflare-one/team-and-resources/devices/cloudflare-one-client/configure/route-traffic/split-tunnels/)

O proxy TCP do Gateway permite restringir a rota com políticas de rede. Para limitar a LAN ao seu e-mail, use uma política **Allow** com `User Email` e `Destination IP` em `192.168.31.0/24`, seguida de **Block** para o mesmo destino. [Políticas de rede](https://developers.cloudflare.com/cloudflare-one/traffic-controls/network-policies/)

## Teste de fora de casa

Conecte o Mac ao hotspot do celular, ative o WARP e teste o SSH pelo IP.

```sh
ssh gabriel@192.168.31.147
```

Abra também `http://192.168.31.1/` para testar o painel do Xiaomi pela rota privada. Para usar `ssh dev` sem depender do DNS local, configure `HostName 192.168.31.147` no bloco `Host dev` em `~/.ssh/config`.

Em 2026-12-05, o túnel e a rota estavam ativos. O mini-PC alcançou o SSH e o painel do Xiaomi pela LAN. O ajuste do perfil WARP e o teste externo ficaram pendentes, pois o token usado na API recebeu HTTP 403 nos perfis de dispositivo.

## SSH externo dedicado

Em 2026-12-19, foi criado o túnel Cloudflare `minipc-ssh` (`e73b4ed6-cf71-42b3-9c46-cad6bda417b8`), com o conector `minipc-ssh-cloudflared` no Compose `/Projects/minipc-ssh/docker-compose.yml`. A publicação `ssh-minipc.joaogabriel.org` encaminha para `ssh://127.0.0.1:22`. A aplicação **SSH do MiniPC** do Access permite apenas `gabriel@joaogabriel.org` e o ingresso exige o JWT da aplicação. O painel do MiniPC verifica a prontidão do túnel em `127.0.0.1:22501/ready` e o banner do SSH.

No Mac, o binário cloudflared está instalado pelo Homebrew, e o bloco `Host minipc.joaogabriel.org` em `~/.ssh/config` define `Port 22500` e `ProxyCommand /opt/homebrew/bin/cloudflared access ssh --hostname ssh-minipc.joaogabriel.org`. A conexão usa o Cloudflare Access e a chave SSH do usuário.

```sh
ssh gabriel@minipc.joaogabriel.org -p 22500
```

O Cloudflare Tunnel no plano Free usa HTTPS/WebSocket para transportar o SSH. A porta 22500 é a porta configurada no cliente OpenSSH. Para clientes que precisam de um socket TCP local, execute `cloudflared access tcp --hostname ssh-minipc.joaogabriel.org --url 127.0.0.1:22500` e conecte-se a `127.0.0.1:22500`. A porta TCP 22500 diretamente na borda exigiria Spectrum. O comando acima foi validado pelo caminho público com autenticação temporária do Access e a chave SSH, retornando `gabriel-ALLOY9-7940HS`; a credencial de teste foi removida.

Veja o [runbook do SSH](../../../deploy/minipc-ssh/README.md) para configurar outro cliente e recuperar o conector. O alias local `ssh dev` aponta para `192.168.31.147`.

## Links

- Pai: [[MOC-Areas]]
- Relacionadas: [[redmi-ax5400]], [[roteadores]], [[tunel-cloudflare]], [[financeiro2]], [[ssh-keychain]]
