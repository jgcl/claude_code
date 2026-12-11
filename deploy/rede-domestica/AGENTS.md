# Serviços do MiniPC

Para serviços fora da pilha de mídia, use um diretório próprio `/Projects/<serviço>` no MiniPC, com um Compose, dados persistentes e um túnel Cloudflare exclusivos. Nomeie o contêiner da aplicação com o nome do serviço e o conector como `<serviço>-cloudflared`. Configure o domínio local no AdGuard e no Caddy e mantenha as políticas do Cloudflare Access do domínio quando já existirem.

Use a rede externa `media-automation` para integrações entre serviços de mídia e para o Caddy e o painel. Mantenha as aplicações de mídia no Compose e no túnel compartilhados de `/Projects/media`. Guarde a biblioteca e os downloads em `/Projects/media/data` para que as aplicações usem os mesmos caminhos em `/media` dentro dos contêineres.
