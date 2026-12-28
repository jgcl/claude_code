---
title: Eden no MiniPC
aliases: [Eden Emulator, emulador de Switch no MiniPC, Radeon 780M no Eden]
tags: [minipc, linux-mint, eden, emulador, radeon]
status: active
created: 2026-12-28
updated: 2026-12-28
---
# Eden no MiniPC

Abra **Eden** pelo menu do Linux Mint 22.3 ou execute `gtk-launch dev.eden_emu.eden` na sessão gráfica de `gabriel`. A biblioteca mostra cinco jogos. O rodapé indica **Vulkan**, **Balanced**, **Docked** e firmware **21.2.0**.

## Configuração de 28/12/2026

O MiniPC `ALLOY9-7940HS` usa um Ryzen 9 7940HS com Radeon 780M. O Eden 0.2.1 usa Vulkan com RADV, resolução 1×, modo dock e cache de shaders em disco. A interface e o idioma do console estão em português do Brasil. A saída de áudio é automática, com volume em 100%.

| Item | Caminho no MiniPC |
|---|---|
| AppImage | `~/Downloads/Eden-Linux-v0.2.1-amd64-clang-pgo.AppImage` |
| Atalho do menu | `~/.local/share/applications/dev.eden_emu.eden.desktop` |
| Configuração | `~/.config/eden/qt-config.ini` |
| Jogos e complementos | `/Projects/emulador_eden/GAMES_FILES/` |
| Firmware instalado | `~/.local/share/eden/nand/system/Contents/registered/` |
| Chaves locais | `~/.local/share/eden/keys/` |
| Saves do perfil Linux | `~/.local/share/eden/nand/user/save/` |
| Log | `~/.local/share/eden/log/eden_log.txt` |
| Cópia da configuração anterior | `~/.local/state/eden-rozry1yq/qt-config.ini` |

O atalho aponta para o AppImage em Downloads. Se mover o arquivo, ajuste `Exec` e `TryExec` no atalho. A verificação automática de atualizações do AppImage está desativada.

O Eden varre as subpastas de `GAMES_FILES` e usa as atualizações e DLCs dali. Os 234 arquivos do firmware vieram de `/Projects/emulador_eden/Firmware.21.2.0/`. Os saves do Windows continuam em `/Projects/emulador_eden/AppData-Roaming-eden/nand/user/save/`. O perfil Linux começou sem esses saves.

## Testes

Os cinco jogos abriram em um perfil temporário. O teste de corrida usou o teclado. No Mario Kart, **Q + E** equivale a **L + R** e **C** equivale a **A**. Nenhum controle estava conectado.

| Jogo | Versão | Resultado |
|---|---|---|
| Mario Kart 8 Deluxe | 3.0.5 | 60 FPS durante a corrida no Estádio Mario Kart |
| Boomerang Fu | 1.0 | Tela inicial e dois DLCs reconhecidos |
| Super Smash Bros. Ultimate | 13.0.2 | Introdução e 99 DLCs reconhecidos |
| Super Mario Party Jamboree | 2.3.0 | Introdução em português |
| Very Very Valet | 2.2 | Menu principal |

O Eden 0.2.1 não aplicou a atualização `.nsz` do Boomerang Fu. O suporte ao formato entrou no código do Eden depois da versão 0.2.1. [Suporte a NSZ e XCZ](https://git.eden-emu.dev/eden-emu/eden/pulls/4552)

## RAM da Radeon 780M

**Manter 1 GB reservado na BIOS** para o Eden. O Linux informou 31 GiB de RAM online e um limite de 15,1 GiB de memória compartilhada para a GPU (GTT). Durante a corrida, o processo do Eden usou cerca de 310 MiB da reserva e 807 MiB de memória compartilhada.

Se algum jogo apresentar texturas ausentes ou de baixa resolução, testar **2 GB** em `UMA Frame Buffer Size` e repetir a mesma cena. [Orientação da AMD](https://www.amd.com/en/resources/support-articles/faqs/Pa-280.html) · [Memória da GPU no Linux](https://docs.kernel.org/next/gpu/amdgpu/debugfs.html)

## Links
- Pai: [[MOC-Areas]]
- Relacionadas: [[rustdesk-hdmi-dummy]]
