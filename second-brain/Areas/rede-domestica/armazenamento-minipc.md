---
title: Armazenamento do MiniPC — opções de expansão
aliases: [expandir disco do MiniPC, migrar torrents, fundir partições, GParted Live]
tags: [rede-domestica, minipc, armazenamento, midia, gparted, qbittorrent]
status: active
created: 2026-12-21
updated: 2026-12-21
---
# Armazenamento do MiniPC — opções de expansão

**Estado em 2026-12-21:** planejamento. As duas opções foram investigadas por leitura e aguardam a escolha de Gabriel. Nenhuma alteração de partição ou migração foi executada.

## Disposição atual

SSD NVMe de 1 TB (`/dev/nvme0n1`, tabela GPT), com Linux Mint inicializado em UEFI. Disposição física verificada no MiniPC depois de liberar a antiga partição de 100 GB.

| Ordem física | Dispositivo | Capacidade decimal | Uso |
| --- | --- | ---: | --- |
| 1 | Espaço não alocado | 100,002 GB | Disponível |
| 2 | `/dev/nvme0n1p2` | 199,999 GB | Ext4 montado em `/` |
| 3 | `/dev/nvme0n1p3` | 16 GB | Swap |
| 4 | `/dev/nvme0n1p4` | 512 MB | EFI (FAT), montada em `/boot/efi` |
| 5 | Espaço não alocado | 683,692 GB | Disponível |

Total não alocado aproximadamente 784 GB (729,9 GiB). A raiz tinha 48,5 GB disponíveis e 74% de ocupação segundo `df`. O diretório `/Projects/media/data` ocupava 82 GiB, contando hardlinks uma única vez, e estava no mesmo sistema de arquivos da raiz.

Verificações de leitura, a repetir antes de qualquer execução.

```sh
lsblk -b -o NAME,SIZE,START,TYPE,FSTYPE,MOUNTPOINTS,PARTUUID
findmnt -T /Projects/media/data
df -h / /Projects/media/data
swapon --show
cat /etc/fstab
du -shx /Projects/media/data
```

## Opção 1 — mover torrents e biblioteca para uma partição de 684 GB

**Opção recomendada para a pilha de mídia.** Cria uma partição Ext4 nos 683,7 GB livres no fim do SSD, deixa a área de 100 GB disponível e preserva as partições atuais de sistema, swap e EFI. O Linux pode permanecer iniciado durante a operação, com uma parada temporária dos serviços de mídia para concluir a cópia e trocar o ponto de montagem.

É necessário migrar a árvore inteira `/Projects/media/data`, que contém `downloads/`, `filmes/` e `series/`. Sonarr e Radarr criam hardlinks da pasta de downloads para a biblioteca. A cópia precisa preservar esses vínculos e manter todas as pastas no mesmo sistema de arquivos. A configuração do qBittorrent, incluindo os arquivos `.torrent`, `.fastresume` e estatísticas, fica em `/Projects/media/qbittorrent/config/`. Os demais aplicativos também têm diretórios `config/` separados da biblioteca.

### Preparar e copiar

1. Confirmar novamente a tabela de partições, o espaço não alocado no final do SSD, a origem da biblioteca e os torrents ativos. Fazer backup externo dos dados e das configurações importantes antes de particionar.
2. Criar uma partição Ext4 apenas no espaço livre de aproximadamente 684 GB. Conferir seu dispositivo e UUID pelo `lsblk -f`, que poderá receber uma numeração diferente da ordem física.
3. Montar temporariamente a nova partição em `/mnt/media-novo`. Confirmar com `findmnt -T /mnt/media-novo` que o destino é o novo volume antes de copiar.
4. Copiar a árvore preservando permissões, proprietários, ACLs, atributos estendidos e hardlinks. Executar como usuário privilegiado, seguindo a regra de sudo do MiniPC.

   ```sh
   rsync -aHAX --numeric-ids /Projects/media/data/ /mnt/media-novo/
   ```

   A primeira cópia pode ocorrer com os serviços ativos. O source e o destino serão reconciliados após a parada dos serviços. Documentação [rsync](https://download.samba.org/pub/rsync/rsync.1) e [hardlinks no Servarr](https://wiki.servarr.com/docker-guide).

### Troca de armazenamento

5. Pausar o Autobrr e desligar os contêineres de mídia que usam a biblioteca, incluindo qBittorrent, Sonarr, Radarr, Jellyfin e Bazarr. Impedir novos downloads durante a troca. Parar temporariamente o timer `media-disk-guard.timer` e verificar se sua execução em andamento terminou.
6. Fazer uma sincronização final a partir da origem agora estável. Revisar primeiro a simulação da sincronização com checksums. Confirmar a identidade do destino e excluir o diretório padrão `lost+found` da comparação.

   ```sh
   rsync -aHAXnci --numeric-ids --delete --exclude=/lost+found /Projects/media/data/ /mnt/media-novo/
   ```

   Depois de revisar a saída, concluir a sincronização real no novo volume temporário e repetir a verificação por checksum. Conferir também contagem de arquivos, ocupação e pares de hardlinks entre `downloads/` e as bibliotecas.
7. Renomear o diretório original `/Projects/media/data` para `/Projects/media/data-antes-migracao` e criar o ponto de montagem vazio no endereço original. Desmontar o volume temporário e montar a nova partição pelo UUID em `/Projects/media/data`.
8. Registrar a montagem Ext4 em `/etc/fstab` com o UUID confirmado, mantendo a montagem obrigatória durante a inicialização. Verificar que os contêineres só iniciam depois de a partição correta estar montada. Confirmar que `findmnt` e `df` apontam para o novo volume e que os diretórios `downloads`, `filmes` e `series` estão acessíveis.

### Validar e liberar o espaço antigo

9. Reiniciar os contêineres de mídia e reativar o timer de proteção de disco. Conferir login, biblioteca, permissões, hardlinks e conectividade das integrações. Os mapeamentos Docker de `/media` e `/media/downloads` seguem apontando para os mesmos caminhos do host.
10. Conferir todos os torrents no qBittorrent, incluindo progresso, paths e status dos trackers. A mesma configuração e os mesmos caminhos permitem retomar os seeds e downloads incompletos. Se um torrent acusar arquivos ausentes, verificar a montagem e a integridade, fazendo uma rechecagem forçada quando necessário.
11. Confirmar que o `media-disk-guard.timer` e `/Projects/media/ops/autobrr-space.sh` medem a partição nova, usando o caminho dos downloads. Verificar a saúde no painel do MiniPC. Testar a montagem persistente em uma reinicialização planejada.
12. Manter `data-antes-migracao` como cópia local de recuperação até concluir a validação. Autorizar a remoção da cópia antiga somente depois de confirmar os arquivos, os torrents, os serviços e o backup externo. A remoção libera aproximadamente 82 GiB da partição raiz.

**Recuperação antes de remover a origem antiga:** parar os serviços, desfazer a montagem, corrigir a entrada de `/etc/fstab`, restaurar o nome do diretório original e testar o retorno dos serviços. A configuração do qBittorrent e dos outros aplicativos permanece na mesma localização.

## Opção 2 — fundir o espaço na partição raiz com GParted Live

O objetivo é ter uma única raiz Ext4 de aproximadamente 984 GB (capacidade bruta), além da pequena EFI e do swap. Como a partição raiz é diretamente Ext4 e exige espaço contíguo, é preciso deslocar as partições que separam os espaços não alocados e mover o início da raiz. Layout proposto, da esquerda para a direita.

| Partição | Tamanho aproximado |
| --- | ---: |
| EFI (`nvme0n1p4`) | 512 MB |
| Swap (`nvme0n1p3`) | 16 GB |
| Linux Ext4 (`nvme0n1p2`, `/`) | 984 GB |

### Antes de reiniciar

1. Fazer backup externo da raiz e das configurações importantes, preferencialmente uma imagem recuperável das partições do disco. Registrar a tabela GPT, os UUIDs, o conteúdo da EFI, as entradas UEFI e o `/etc/fstab`. Confirmar a possibilidade de recuperar o backup e ter acesso ao console local.
2. Preparar um pendrive de [GParted Live](https://gparted.org/livecd.php) com inicialização UEFI. O [manual do GParted](https://gparted.org/display-doc.php?name=help-manual) descreve a movimentação, o redimensionamento e o risco de falha de boot.
3. Para ensaiar, usar uma máquina virtual com uma imagem de disco de teste com o mesmo layout GPT. O GParted normal no Linux em execução permite inspecionar o disco, mas a raiz montada limita a movimentação. A fila de operações será recriada na sessão Live antes da confirmação.

### Sequência no GParted Live

1. Encerrar o Linux normalmente e inicializar pelo pendrive em modo UEFI. Selecionar o SSD de 1 TB e conferir o modelo, os tamanhos e o layout atual. Desmontar os sistemas de arquivos e desativar o swap se estiver ativo.
2. Mover a EFI `nvme0n1p4` para o início do disco, dentro dos 100 GB livres, com alinhamento MiB. Preservar o tamanho, o sistema de arquivos FAT e a flag ESP/boot.
3. Mover o swap `nvme0n1p3` para imediatamente depois da EFI, mantendo aproximadamente 16 GB. Conferir a identificação do swap após a operação.
4. Usar **Resize/Move** na raiz `nvme0n1p2` para ocupar o espaço contíguo restante. Ela será deslocada para a esquerda e expandida à direita até o final do disco, mantendo o Ext4 e os dados existentes.
5. Revisar a fila de operações e o layout final previsto antes de confirmar **Apply All Operations**. Essa é a etapa de escrita real. A movimentação pode demorar e precisa de energia estável.
6. Conferir o resultado pelo GParted e executar a verificação offline do sistema de arquivos. Conferir todos os UUIDs contra o `/etc/fstab`, incluindo a entrada de swap. Se algum UUID mudar, corrigir sua referência e a configuração de retomada do Linux quando aplicável.
7. Confirmar a EFI e as entradas de boot UEFI. A mudança de posição da EFI ou raiz pode exigir reinstalação/reparo do GRUB e atualização das entradas UEFI pela sessão Live. Preparar essa recuperação antes de retirar o pendrive.
8. Reiniciar no sistema instalado, verificar `df -h /`, a montagem da EFI, o swap e os serviços. O sistema de arquivos terá capacidade útil menor que os 984 GB brutos devido à formatação e às reservas.

### Torrents e validação

Se o redimensionamento e o boot forem concluídos com sucesso, a raiz mantém os caminhos originais dos aplicativos, dos arquivos e dos hardlinks. O qBittorrent retoma os torrents da configuração persistente. Conferir os seeds, progresso, trackers, biblioteca, painel do MiniPC, as proteções de disco e os contêineres depois da inicialização.

A movimentação da raiz e da EFI possui risco maior de perda de dados ou falha de inicialização. O backup recuperável em outro dispositivo e o acesso ao console são necessários para o procedimento. A opção 1 tem menor impacto na inicialização e foi a recomendação para a necessidade atual de ampliar o armazenamento de mídia.

## Links

- Pai: [[MOC-Areas]]
- Relacionadas: [[midia-minipc]], [[painel-minipc]]
