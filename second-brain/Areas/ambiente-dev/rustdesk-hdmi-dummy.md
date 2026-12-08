---
title: Resolução do HDMI dummy no RustDesk
aliases: [RustDesk no MiniPC, monitor fake, resolução do HDMI dummy, xrandr]
tags: [linux-mint, cinnamon, rustdesk, minipc, runbook]
status: active
created: 2026-12-08
updated: 2026-12-08
---
# Resolução do HDMI dummy no RustDesk

O MiniPC roda Linux Mint 22.3 com Cinnamon em X11. O HDMI dummy mantém uma saída de vídeo disponível para acesso remoto via RustDesk. A saída aparece como `HDMI-A-0` no `xrandr`. Para acessar pelo notebook, use 1920 × 1080 a 60 Hz.

## Ajustar pelo terminal

Abra um terminal no MiniPC dentro da sessão do RustDesk e execute:

```bash
xrandr --output HDMI-A-0 --mode 1920x1080 --rate 60
```

A mudança vale para a sessão gráfica atual. Para consultar a resolução ativa e os modos disponíveis, rode `xrandr --current`. O modo ativo aparece com `*`.

Para restaurar o modo anterior de 3840 × 2160 a 59,98 Hz:

```bash
xrandr --output HDMI-A-0 --mode 3840x2160 --rate 59.98
```

## Ajustar pela interface

No Cinnamon, abra **Configurações do Sistema → Monitor** ou rode `cinnamon-settings display`. Selecione **1920 × 1080** e **60 Hz**, clique em **Aplicar** e confirme.

## Links
- Pai: [[MOC-Areas]]
