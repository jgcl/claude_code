#!/usr/bin/env python3
"""Lista os clientes conectados aos pontos de acesso Wi-Fi do minipc."""

import argparse
import json
from pathlib import Path
import re
import subprocess
from tempfile import NamedTemporaryFile
import time


def iw(*args):
    return subprocess.run(["iw", *args], check=True, capture_output=True, text=True).stdout


def access_points():
    points = []
    point = None
    for line in iw("dev").splitlines():
        field, _, value = line.strip().partition(" ")
        if field == "Interface":
            point = {"interface": value, "ssid": "", "channel": None, "frequencyMhz": None}
        elif field.startswith("phy#") or field == "Unnamed/non-netdev":
            point = None
        elif point is not None:
            if field == "ssid":
                point["ssid"] = value
            elif field == "type" and value == "AP":
                points.append(point)
            elif field == "channel" and (match := re.match(r"(\d+) \((\d+) MHz\)", value)):
                point["channel"], point["frequencyMhz"] = map(int, match.groups())
    return points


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


def snapshot():
    points = access_points()
    leases = dhcp_leases() if points else {}
    for point in points:
        clients = []
        for mac, signal in stations(point["interface"]):
            address, name = leases.get(mac, (None, None))
            clients.append({"mac": mac, "ipv4": address, "name": name, "signal": signal})
        point["clients"] = clients
    return {"checkedAt": int(time.time()), "accessPoints": points}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--json", type=Path, metavar="ARQUIVO", help="atualiza o arquivo JSON para o painel")
    args = parser.parse_args(argv)
    data = snapshot()
    if args.json:
        with NamedTemporaryFile(mode="w", encoding="utf-8", dir=args.json.parent, delete=False) as temporary:
            path = Path(temporary.name)
            try:
                json.dump(data, temporary)
                temporary.flush()
                path.replace(args.json)
            finally:
                path.unlink(missing_ok=True)
        return

    points = data["accessPoints"]
    if not points:
        print("Nenhuma interface em modo AP.")
        return

    for point in points:
        interface, ssid, clients = point["interface"], point["ssid"], point["clients"]
        label = f"{interface} ({ssid})" if ssid else interface
        print(f"{label} — {len(clients)} cliente(s) conectado(s)")
        if clients:
            print(f"  {'MAC':17}  {'IPv4 DHCP':15}  {'Nome DHCP':24}  Sinal")
        for client in clients:
            print(f"  {client['mac']:17}  {client['ipv4'] or '-':15}  {client['name'] or '-':24}  {client['signal']}")


if __name__ == "__main__":
    try:
        main()
    except subprocess.CalledProcessError as error:
        raise SystemExit(error.stderr.strip() or str(error)) from None
    except OSError as error:
        raise SystemExit(str(error)) from None
