# SSH externo do MiniPC

O túnel Cloudflare dedicado `minipc-ssh` publica `ssh-minipc.joaogabriel.org` e encaminha SSH a `ssh://127.0.0.1:22` no MiniPC. O CNAME público é proxied e aponta para o UUID do próprio túnel. A aplicação **SSH do MiniPC** do Cloudflare Access permite somente `gabriel@joaogabriel.org`. No ingresso, configure `originRequest.access.required: true`, `teamName: jgcl88` e o AUD dessa aplicação. Termine a lista com `http_status:404`.

Guarde o token de execução em `~/.config/cloudflared/minipc-ssh/token`, com permissão `0444` dentro do diretório `minipc-ssh` de permissão `0700`. No MiniPC:

```sh
mkdir -p /Projects/minipc-ssh
cp /Projects/claude_code/deploy/minipc-ssh/docker-compose.yml /Projects/minipc-ssh/
cd /Projects/minipc-ssh
docker compose up -d
curl -fsS http://127.0.0.1:22501/ready
```

O conector usa a rede do host e publica métricas apenas em loopback. O painel do MiniPC consulta a prontidão nessa porta e o banner SSH da porta 22.

## Cliente SSH

O plano Free do Cloudflare Tunnel transporta SSH por WebSocket no HTTPS. O cliente precisa do `cloudflared`. A porta 22500 faz parte do comando SSH configurado no cliente. Para um socket TCP local nessa porta, use a alternativa abaixo. A exposição de uma porta TCP diretamente na borda da Cloudflare exigiria Spectrum.

No Mac, instale `brew install cloudflared` e acrescente ao `~/.ssh/config`:

```sshconfig
Host minipc.joaogabriel.org
    User gabriel
    Port 22500
    ProxyCommand /opt/homebrew/bin/cloudflared access ssh --hostname ssh-minipc.joaogabriel.org
    ServerAliveInterval 30
    ServerAliveCountMax 3
```

Ajuste o caminho do binário em outras plataformas. O navegador solicita login no Cloudflare Access e o OpenSSH autentica a conta `gabriel` com sua chave. Verifique a chave do host na primeira conexão. No Mac já configurado, `HostKeyAlias 192.168.31.147` usa a chave conhecida do MiniPC.

```sh
ssh gabriel@minipc.joaogabriel.org -p 22500
```

Para abrir a porta TCP **local** 22500 para outro cliente SSH, mantenha o primeiro comando em execução e conecte em outro terminal:

```sh
cloudflared access tcp --hostname ssh-minipc.joaogabriel.org --url 127.0.0.1:22500
ssh gabriel@127.0.0.1 -p 22500
```

[Documentação Cloudflare sobre SSH com cloudflared](https://developers.cloudflare.com/cloudflare-one/networks/connectors/cloudflare-tunnel/use-cases/ssh/ssh-cloudflared-authentication/).
