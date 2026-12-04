---
title: OpenRouter — API pública de modelos
aliases: [openrouter, openrouter models api, api/v1/models, catálogo openrouter]
tags: [openrouter, api, modelos, preços]
status: active
created: 2026-11-14
updated: 2026-11-14
---
# OpenRouter — API pública de modelos

`GET https://openrouter.ai/api/v1/models` é público: responde sem API key. Verificado em 2026-11-14 com 471 modelos no catálogo.

```bash
curl -s https://openrouter.ai/api/v1/models | jq '.data | length'
```

## Campos úteis de cada modelo
| campo | o que é |
|---|---|
| `id` | `autor/slug`, ex. `deepseek/deepseek-v4.1-flash-1017` |
| `name` | nome de exibição |
| `context_length` | janela de contexto |
| `top_provider.max_completion_tokens` | saída máxima |
| `pricing.prompt` / `.completion` | **USD por token** (multiplicar por 1e6 p/ preço por milhão) |
| `pricing.input_cache_read` | leitura de cache |
| `architecture.modality` | ex. `text+image->text` |
| `created` | unix timestamp do lançamento |
| `description` | texto do fornecedor, sem benchmark |

Detalhes por modelo (provedores, uptime, quantização, latência): `GET https://openrouter.ai/api/v1/models/{autor}/{slug}/endpoints`.

## Filtrar por família
```bash
curl -s https://openrouter.ai/api/v1/models \
| jq -r '.data[] | select(.id|test("deepseek|kimi|moonshot|glm|z-ai"))
| [.id, .context_length, .top_provider.max_completion_tokens,
   (.pricing.prompt*1e6|floor), (.pricing.completion*1e6|floor)] | @tsv'
```

## Sintaxe nos ids
- `:batch` — mesma versão, ~50% mais barato, resposta assíncrona (não serve para chat interativo).
- prefixo `~` — alias com roteamento automático (ex. `~deepseek/deepseek-flash-latest`); o preço é o do endpoint escolhido, não é modelo próprio.

## Snapshot dos topo de linha (2026-11-14, preço $/M in-out)
| casa | modelo | ctx | in | out |
|---|---|---|---|---|
| DeepSeek | `deepseek/deepseek-v4-pro-0813` (GA, MoE 1,6T/49B ativos) | 1.048.576 | 0,111 | 4,44 |
| DeepSeek (custo) | `deepseek/deepseek-v4.1-flash-1017` (geração mais nova) | 1.048.576 | 0,038 | 0,50 |
| Kimi | `moonshotai/kimi-k3.1-pro` (flagship, sucessor do K3, 2,8T base) | 1.048.576 | 2,00 | 10,00 |
| GLM | `z-ai/glm-5.3` (reasoning, 943k saída) | 1.048.576 | 0,084 | 3,60 |
| GLM (velocidade) | `z-ai/glm-5.3-prime` (mesmo 5.3, 1,5-2x throughput, 131k saída) | 1.000.000 | 2,80 | 8,80 |

Famílias baratas: DeepSeek `v4-flash*`, GLM `5.3-flash`/`5.3-flashx`, Kimi `k2.x`. Aliases disponíveis: `~deepseek/deepseek-pro-latest`, `~deepseek/deepseek-flash-latest`, `~deepseek/deepseek-v4-flash-latest`, `~moonshotai/kimi-latest`, `~z-ai/glm-latest`, `~z-ai/glm-flash-latest`.

## Armadilhas
- **Sem benchmark** nas descrições: "topo de linha" é rótulo do fornecedor. Não inferir qualidade de preço.
- Preços inconsistentes aparecem no catálogo (ex. `z-ai/glm-5.2` a 0,007 in e `moonshotai/kimi-k3` a 16 out): conferir em `/endpoints` antes de usar como referência.
- Preço é por token; valor não multiplicado por 1e6 engana por 6 ordens de grandeza.
- `pricing` pode variar por endpoint/provedor — o topo do JSON é só o `top_provider`.

## Links
- Pai: [[MOC-Resources]]
- Relacionadas: [[session-recall]], [[claudinho]]
