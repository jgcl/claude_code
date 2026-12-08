# Serviços do MiniPC

Para instalar um serviço novo, use um diretório próprio `/Projects/<serviço>` no MiniPC, com um Compose, dados persistentes e um túnel Cloudflare exclusivos. Nomeie o contêiner da aplicação com o nome do serviço e o conector como `<serviço>-cloudflared`. Configure o domínio local no AdGuard e no Caddy e mantenha as políticas do Cloudflare Access do domínio quando já existirem.

Use a rede externa `media-automation` para integrações entre serviços de mídia e para o Caddy e o painel. Mantenha os arquivos de biblioteca e download em `/Projects/media` para que as aplicações acessem os mesmos arquivos pelos caminhos `/media` dentro dos contêineres.
