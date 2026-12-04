---
title: opencode - Plugin failed crg-plugin.ts (code-review-graph)
aliases: [crg-plugin, code-review-graph plugin, plugin failed opencode]
tags: [opencode, plugin, troubleshooting, runbook]
status: active
created: 2026-11-12
updated: 2026-11-12
---
# opencode - Plugin failed crg-plugin.ts (code-review-graph)

## Sintoma
Ao abrir o opencode: `Plugin failed: /Users/gabriel/.config/opencode/plugins/crg-plugin.ts` / `Run /plugins to view details.`

## Causa
O arquivo foi gerado por `code-review-graph install --platform opencode` com uma API que o opencode não tem: `export default (app) => { app.on("file.edited", ...) }`. Plugin válido exporta função nomeada `Plugin` que recebe `{ $, client }` e devolve objeto de hooks (`event`, `tool.execute.before`).

## O que foi tentado
- Reescrever no formato correto (`export const CrgPlugin: Plugin = async ({ $, client }) => ({ event, "tool.execute.before" })`): passou no `tsc`, mas o erro continuou após reiniciar.
- Solução final (2026-11-12): remover o arquivo `~/.config/opencode/plugins/crg-plugin.ts`. Nenhuma config (`opencode.json`, `opencode.jsonc`) o referenciava. Erro sumiu.

## Atenção
Rodar `code-review-graph install --platform opencode` de novo recria o arquivo quebrado e o erro volta. A pasta `plugins/caveman` é outro plugin e não tem relação.

## Links
- Pai: [[MOC-Areas]]
- Relacionadas: [[claudinho]]
