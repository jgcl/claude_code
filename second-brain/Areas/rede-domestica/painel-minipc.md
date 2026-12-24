---
title: Painel de serviços do MiniPC
aliases: [dashboard MiniPC, painel MiniPC, layouts do MiniPC]
tags: [rede-domestica, minipc, painel, layout, hallmark, impeccable]
status: active
created: 2026-12-21
updated: 2026-12-24
---
# Painel de serviços do MiniPC

O painel publicado está em [minipc.joaogabriel.org](https://minipc.joaogabriel.org/), com 22 serviços em cinco abas: Rede e acesso (inclui Wi-Fi), Monitoramento e alertas, Métricas e diagnóstico, Aplicativos pessoais, e Filmes e séries.

Em 2026-12-21, a divisão em abas foi publicada e o layout foi refinado com Impeccable. O cabeçalho ficou mais compacto, os endereços e certificado passaram a um controle expansível, os links têm área de toque de pelo menos 44 px e os cartões ocupam duas colunas no desktop. O arquivo de produção é `/Projects/claude_code/deploy/rede-domestica/minipc/index.html` no MiniPC. O commit da revisão é `39bacc4` em `main`.

O Autobrr foi adicionado à aba Filmes e séries em 2026-12-21, com [HTTPS local](https://autobrr.home.joaogabriel.org/) e checagem de disponibilidade em `minipc/check.py` pelo endpoint `/`. O cartão e o status online foram validados também pelo endereço público do painel. Commit `8bc3a04` em `main`. A configuração da aplicação está em [[midia-minipc]].

Em 2026-12-24, a aba Rede e acesso ganhou o cartão **Roteador Goin**, com links para [HTTPS local](https://goin.home.joaogabriel.org/), [privado](https://goin.local/) e [público](https://goin.joaogabriel.org/). O monitor consulta a página inicial por HTTPS local a cada 30 segundos. O painel público exibiu **Disponível** para a Goin e **Fora do ar** para a Vivo. Commit `0f1907c` em `main`. Veja [[roteadores]].

## Alternativas de layout (Hallmark)

Em 2026-12-21, foram criadas três prévias HTML independentes no Mac, em `~/Downloads/minipc-layouts-hallmark/`. As três foram abertas no Google Chrome para avaliação.

| Layout | Arquivo | Características |
|---|---|---|
| Lista operacional (Furrow) | `index.html` | Tema claro, lista compacta por categoria e botões de acesso direto. |
| Menu lateral (Rim) | `menu-lateral.html` | Tema escuro, menu lateral no desktop e seletor de categorias no celular. |
| Categorias expansíveis (Cobalt) | `categorias.html` | Tema claro, categorias recolhíveis com contagem de serviços. |

Para reabrir as três prévias no Mac:

```sh
open -a 'Google Chrome' ~/Downloads/minipc-layouts-hallmark/{index,menu-lateral,categorias}.html
```

As prévias usam os links reais dos 20 serviços, as descrições e uma captura do status de 2026-12-21 às 09:51 (BRT). O link de Wi-Fi abre o painel publicado, que apresenta os clientes em tempo real. As prévias foram verificadas em larguras de 320 a 1280 px, com o Hallmark sem apontamentos. Os arquivos são locais ao Mac; o vault registra seus caminhos.

**Decisão pendente:** Gabriel vai avaliar as três alternativas e indicar se gostou de alguma. A versão Impeccable continua publicada. Aguardar a escolha antes de implementar ou publicar qualquer alternativa.

## Links
- Pai: [[MOC-Areas]]
- Relacionadas: [[hotspot-minipc]], [[midia-minipc]], [[roteadores]], [[acesso-remoto-cloudflare]]
