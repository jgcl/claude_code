---
title: Cota do OpenCode com ChatGPT e Codex
aliases: [quota OpenCode, cota do Codex, limites da API OpenAI]
tags: [opencode, codex, openai]
status: active
created: 2026-12-05
updated: 2026-12-05
---
# Cota do OpenCode com ChatGPT e Codex

- **Login ChatGPT (OAuth):** chamadas do OpenCode consomem a cota da assinatura ChatGPT. Com a mesma conta, OpenCode e Codex compartilham a cota. Enviar mensagens pela API HTTP do próprio OpenCode usa a conexão do servidor OpenCode.
- **Chave `OPENAI_API_KEY`:** chamadas diretas à API da OpenAI são cobradas por tokens e seguem [limites do projeto e da organização](https://platform.openai.com/settings/organization/limits), separados da assinatura ChatGPT.

## Como consultar

1. Rode `opencode auth list --format json` na máquina que atende a sessão. Na integração `openai`, `method: oauth` indica login ChatGPT. O comando identifica o tipo de conexão; confirme que a conta é a mesma do Codex antes de usar seu saldo como referência.
2. Abra o [painel de uso do Codex](https://chatgpt.com/codex/settings/usage) com essa conta ou rode `/status` numa sessão ativa do Codex CLI. No Plus, consulte as janelas de 5 horas e semanal. O consumo varia com modelo, contexto, ferramentas e tamanho da tarefa.
3. Para consultar por programa, use `account/rateLimits/read` no [Codex App Server](https://developers.openai.com/codex/app-server). Cada janela retorna `usedPercent` (restante = `100 - usedPercent`), `windowDurationMins` e `resetsAt` (timestamp Unix em segundos).

A rota `GET /api/experimental/usage/limits` do OpenCode V2 só informa a cota do OpenCode Go e os orçamentos do OpenCode Console. `data: null` nessa rota não indica falta de cota ChatGPT.

Fontes: [OpenCode: provedor ChatGPT](https://opencode.ai/docs/providers/#chatgpt), [OpenCode: API](https://opencode.ai/docs/api#tag-usage), [OpenAI: limites do Codex](https://developers.openai.com/codex/pricing#where-can-i-see-my-current-usage-limits).

## Links
- Pai: [[MOC-Areas]]
- Relacionadas: [[opencode-cli-config]], [[opencode-web-chrome]]
