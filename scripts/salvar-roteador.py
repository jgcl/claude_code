#!/usr/bin/env python3
"""Cadastra credenciais do modem ou do Wi-Fi no chaveiro via kcenv."""

import argparse
import getpass
import ipaddress
import json
from pathlib import Path
import subprocess
import warnings


ROTEADORES = ("xiaomi", "vivo", "goin")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("roteador", nargs="?", choices=ROTEADORES)
    roteador = parser.parse_args(argv).roteador
    if roteador is None:
        roteador = input("Roteador [xiaomi/vivo/goin]: ").strip().lower()
        if roteador not in ROTEADORES:
            parser.error("Escolha xiaomi, vivo ou goin.")

    opcao = input("Cadastro [1 = Modem / 2 = Wi-Fi]: ").strip()
    if opcao not in ("1", "2"):
        parser.error("Escolha 1 (Modem) ou 2 (Wi-Fi).")

    with warnings.catch_warnings():
        warnings.simplefilter("error", getpass.GetPassWarning)
        if opcao == "1":
            tipo, nome_arquivo, chave = "Modem", ".env", "ROTEADOR_CREDENCIAIS"
            ip = getpass.getpass("IP do roteador (oculto): ").strip()
            try:
                ipaddress.ip_address(ip)
            except ValueError:
                parser.error("Informe um endereço IPv4 ou IPv6 válido.")
            usuario = getpass.getpass("Usuário (Enter se o painel só pedir senha): ")
            dados = {"ip": ip, "usuario": usuario}
        else:
            tipo, nome_arquivo, chave = "Wi-Fi", "wifi.env", "ROTEADOR_WIFI_CREDENCIAIS"
            ssid = getpass.getpass("Nome da rede Wi-Fi (SSID, oculto): ")
            if not ssid:
                parser.error("Informe o nome da rede Wi-Fi.")
            dados = {"ssid": ssid}
        senha = getpass.getpass("Senha: ")
    if not senha:
        parser.error("A senha ficou vazia.")

    arquivo = Path.home() / ".config/kcenv/roteadores" / roteador / nome_arquivo
    arquivo.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    arquivo.touch(mode=0o600, exist_ok=True)
    credenciais = json.dumps({**dados, "senha": senha})
    # Um item por tipo de credencial mantém os campos juntos numa atualização.
    subprocess.run(
        ["kcenv", "add", str(arquivo), chave],
        input=credenciais,
        text=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        check=True,
    )
    print(f"Credenciais salvas no chaveiro ({roteador} · {tipo}).")


if __name__ == "__main__":
    try:
        main()
    except getpass.GetPassWarning:
        raise SystemExit("Execute em um terminal com entrada oculta.") from None
    except (EOFError, KeyboardInterrupt):
        raise SystemExit("\nOperação cancelada.") from None
    except subprocess.CalledProcessError:
        raise SystemExit(
            "Falha no cadastro pelo kcenv. Confira se o chaveiro está desbloqueado."
        ) from None
    except OSError:
        raise SystemExit("Falha ao acessar o diretório local ou executar o kcenv.") from None
