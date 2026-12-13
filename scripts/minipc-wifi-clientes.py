#!/usr/bin/env python3
"""Lista os clientes conectados aos pontos de acesso Wi-Fi do minipc."""

from pathlib import Path
import re
import subprocess
import time


def iw(*args):
    return subprocess.run(["iw", *args], check=True, capture_output=True, text=True).stdout


def access_points():
    interface = ssid = ""
    for line in iw("dev").splitlines():
        field, _, value = line.strip().partition(" ")
        if field == "Interface":
            interface, ssid = value, ""
        elif field == "ssid":
            ssid = value
        elif field == "type" and value == "AP":
            yield interface, ssid


def dhcp_leases():
    try:
        lines = Path("/run/minipc-wifi-dhcp/leases").read_text(errors="replace").splitlines()
    except (FileNotFoundError, PermissionError):
        return {}

    now = time.time()
    leases = {}
    for line in lines:
        fields = line.split()
        if len(fields) < 4 or not fields[0].isdecimal():
            continue
        expires = int(fields[0])
        if 0 < expires <= now:
            continue
        mac, address, hostname = fields[1:4]
        name = "".join(char for char in hostname if char.isprintable())
        leases[mac.lower()] = (address, name if name and name != "*" else "-")
    return leases


def stations(interface):
    dump = iw("dev", interface, "station", "dump")
    for entry in re.split(r"^Station ", dump, flags=re.MULTILINE)[1:]:
        header, *lines = entry.splitlines()
        properties = {}
        for line in lines:
            field, separator, value = line.strip().partition(":")
            if separator:
                properties[field] = value.strip()
        if properties.get("associated") == "no" or properties.get("authorized") == "no":
            continue
        signal = properties.get("signal avg", properties.get("signal", "-"))
        yield header.split()[0].lower(), signal


def main():
    points = list(access_points())
    if not points:
        print("Nenhuma interface em modo AP.")
        return

    leases = dhcp_leases()
    for interface, ssid in points:
        clients = list(stations(interface))
        label = f"{interface} ({ssid})" if ssid else interface
        print(f"{label} — {len(clients)} cliente(s) conectado(s)")
        if clients:
            print(f"  {'MAC':17}  {'IPv4 DHCP':15}  {'Nome DHCP':24}  Sinal")
        for mac, signal in clients:
            address, name = leases.get(mac, ("-", "-"))
            print(f"  {mac:17}  {address:15}  {name:24}  {signal}")


if __name__ == "__main__":
    try:
        main()
    except subprocess.CalledProcessError as error:
        raise SystemExit(error.stderr.strip() or str(error)) from None
    except OSError as error:
        raise SystemExit(str(error)) from None
