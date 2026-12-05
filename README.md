# Ferramentas do Claude Code

Este repositório centraliza configurações, scripts locais, notas operacionais e o indexador de sessões usado pelo Claude Code.

- [`CLAUDE.global.md`](CLAUDE.global.md) é o modelo de instruções globais para o Claude Code.
- [`scripts/`](scripts/) reúne utilitários que interagem com o ambiente do host.
- [`second-brain/`](second-brain/) é o vault deste repositório. Consulte o [`AGENTS.md`](AGENTS.md) antes de ler ou alterar as notas.
- [`session-recall/`](session-recall/) contém o plugin e a CLI de busca local.

## Executar o indexador em Docker

Na raiz do repositório, use Docker com o plugin Compose.

```sh
mkdir -m 700 -p session_recall_data
SESSION_RECALL_UID=$(id -u) SESSION_RECALL_GID=$(id -g) docker compose run --rm session-recall stats
```

O Compose guarda o índice SQLite em `session_recall_data/index.db`. O diretório é ignorado pelo Git e pelo build Docker e permanece após `docker compose down`. O índice pode conter dados sensíveis de sessões. Mantenha-o com acesso restrito.

Para indexar arquivos, coloque cópias das fontes sob `session_recall_data/` nos caminhos esperados pelo plugin em `HOME=/data`. Para notas, defina `SESSION_RECALL_NOTES_DIR=/data/notes` no ambiente do Compose e use `docker compose run --rm session-recall sync`. O modo Docker usa os dados fornecidos ao contêiner. Hooks do Claude Code e scripts que dependem de ferramentas e credenciais locais continuam instalados no host. Consulte a [documentação do plugin](session-recall/README.md) para o uso nativo e recursos opcionais.
