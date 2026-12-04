---
title: opencode — settings da CLI (cli.json)
aliases: [opencode cli.json, opencode tabs]
tags: [opencode, config]
status: active
created: 2026-11-13
updated: 2026-11-13
---
# opencode — settings da CLI (cli.json)

Preferences do terminal ficam separadas do `opencode.json` (server/projeto), em `~/.config/opencode/cli.json` (ou `$XDG_CONFIG_HOME/opencode/cli.json`). Sem arquivo por projeto. Doc: https://opencode.ai/docs/cli/config

- `$schema`: `https://opencode.ai/v2/cli.json`
- Recarrega ao salvar, sem restart. Também dá para mudar na TUI: `Ctrl+P` → **Open settings**.
- Override inline pontual: `OPENCODE_CLI_CONFIG_CONTENT='{"tabs":{"mode":"off"}}' opencode`.

## Abas de sessão (faixa persistente)
Padrão: `tabs.mode: auto` + `tabs.scope: cwd` — reabre as abas de sessões anteriores ao abrir o opencode numa pasta.

- `tabs.mode`: `auto` | `on` | `off` — `off` desliga a faixa persistente e para de reabrir abas por pasta.
- `tabs.scope`: `cwd` (separado por pasta) | `global` (mesmas abas em toda pasta).
- `tabs.layout`: `horizontal` | `vertical`; `tabs.indicators`: `status` | `numbers`.
- Campo legado `tabs.enabled` (bool) ainda funciona; opencode lê sem reescrever o arquivo.

Solução aplicada em 2026-11-13 (pedido: "não reabrir abas de sessões anteriores"):

```json
{
  "$schema": "https://opencode.ai/v2/cli.json",
  "tabs": { "mode": "off" }
}
```

Reverter: `tabs.mode: "on"` ou `"auto"`.

## Outros grupos (não aplicados)
`theme`, `animations`, `cursor`, `mouse`, `scroll`, `prompt` (editor/paste/image_preview), `session` (sidebar, thinking, markdown, tps, new_location, permissions…), `diffs`, `attention`, `highlights`, `terminal`, `mini`, `keybinds` + `leader.timeout`, `plugins`, `debug`, `experimental`. Detalhe de cada campo na doc acima.

## Links
- Pai: [[MOC-Areas]]
- Relacionadas: [[opencode-le-claude-md]], [[opencode-web-chrome]], [[claudinho]]
