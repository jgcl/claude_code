#!/usr/bin/python3
"""Save a global environment variable in GNOME Keyring from a terminal."""

import argparse
from getpass import GetPassWarning, getpass
from pathlib import Path
import re
import subprocess
import sys
import warnings

try:
    import gi
    gi.require_version("Secret", "1")
    from gi.repository import Gio, GLib, Secret
except (ImportError, ValueError):
    sys.exit("Instale python3-gi e gir1.2-secret-1 para acessar o GNOME Keyring.")


def main():
    parser = argparse.ArgumentParser(description="Guarda uma variável global no GNOME Keyring.")
    parser.add_argument("name", nargs="?", metavar="NOME", help="nome da variável de ambiente")
    name = parser.parse_args().name
    if name is None:
        name = input("Nome da variável: ").strip()
    if not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", name):
        sys.exit("Nome de variável inválido. Use letras, números e _, começando por letra ou _.")

    warnings.simplefilter("error", GetPassWarning)
    service = Secret.Service.get_sync(Secret.ServiceFlags.OPEN_SESSION)
    keyring = Secret.Collection.for_alias_sync(service, "default", Secret.CollectionFlags.NONE)
    if keyring is None:
        sys.exit("O Secret Service não tem um chaveiro padrão.")

    if keyring.get_locked():
        password = Secret.Value.new(getpass(f"Senha do chaveiro {keyring.get_label()}: "), -1, "text/plain")
        secret = service.encode_dbus_secret(password)
        collection = GLib.Variant("o", keyring.get_object_path())
        # GNOME's private method unlocks the keyring without a graphical prompt.
        service.get_connection().call_sync(
            "org.freedesktop.secrets", "/org/freedesktop/secrets",
            "org.gnome.keyring.InternalUnsupportedGuiltRiddenInterface", "UnlockWithMasterPassword",
            GLib.Variant.new_tuple(collection, secret),
            None, Gio.DBusCallFlags.NONE, 5000, None,
        )
        del password, secret

    value = getpass(f"Valor de {name}: ")
    if not value:
        sys.exit("Valor vazio. Nenhuma gravação feita.")

    env_file = Path.home() / ".config/kcenv/global.env"
    env_file.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    try:
        env_file.touch(mode=0o600, exist_ok=False)
    except FileExistsError:
        pass
    command = ["kcenv", "add", str(env_file), name]
    return subprocess.run(command, input=value, text=True).returncode


if __name__ == "__main__":
    try:
        sys.exit(main())
    except GetPassWarning:
        sys.exit("Execute o script num terminal com entrada mascarada.")
    except (EOFError, KeyboardInterrupt):
        sys.exit("\nOperação cancelada.")
    except (GLib.Error, OSError) as error:
        sys.exit(f"Falha ao salvar a variável: {error}")
