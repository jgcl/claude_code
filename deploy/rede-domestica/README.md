# Acesso local aos serviços

O Caddy serve HTTPS em `192.168.31.147:443` para a LAN do Xiaomi. Ele alcança Grafana, Bufunfa e AdGuard pelas redes Docker desses serviços, que precisam existir antes de subir o Caddy. O painel do AdGuard também está disponível diretamente na porta `80`. A rede Goin usa a resolução pública pelo proxy DNS de `192.168.1.254`.

No mini-PC, salve um token com `Zone:DNS:Edit` e `Zone:Zone:Read`, restrito a `joaogabriel.org`, em `~/.config/caddy/rede-domestica/cloudflare-token` com permissão `0600`. O volume `caddy_data` guarda os certificados e as chaves entre recriações do contêiner. Mantenha esse volume para o acesso durante quedas de internet.

Execute no diretório deste Compose.

```sh
docker compose up -d --build caddy
docker compose logs caddy
```

De um cliente na LAN, confira os certificados antes de ajustar o DNS.

```sh
for host in grafana bufunfa adguard; do
  domain="$host.joaogabriel.org"
  curl -fsS -o /dev/null -w '%{http_code}\n' \
    --resolve "$domain:443:192.168.31.147" "https://$domain/"
done
```

No AdGuard Home, acrescente o conteúdo de [adguard-rewrites.txt](adguard-rewrites.txt) em **Filtros → Regras de filtragem personalizadas**. Confirme que os três domínios resolvem para `192.168.31.147` via DNS do Xiaomi e abra os serviços por HTTPS. Para reverter, remova as linhas desse arquivo do AdGuard, confirme a resolução pública e pare o serviço com `docker compose stop caddy`.
