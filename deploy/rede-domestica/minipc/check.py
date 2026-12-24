import json
import socket
import time
from concurrent.futures import ThreadPoolExecutor
from http.client import HTTPConnection, HTTPSConnection, HTTPException
from pathlib import Path


SERVICES = {
    "minipc": "/",
    "vivo": "/login.asp",
    "goin": "/",
    "xiaomi": "/cgi-bin/luci/web",
    "grafana": "/api/health",
    "adguard": "/login.html",
    "bufunfa": "/healthz",
    "jellyfin": "/health",
    "seerr": "/api/v1/status",
    "sonarr": "/ping",
    "radarr": "/ping",
    "prowlarr": "/ping",
    "bazarr": "/api/system/ping",
    "qbittorrent": "/",
    "autobrr": "/",
    "prometheus": "/-/ready",
    "alertmanager": "/-/ready",
    "cadvisor": "/containers/",
    "node-exporter": "/metrics",
    "blackbox-exporter": "/metrics",
    "smokeping": "/metrics",
    "speedtest": "/",
}


def is_online(name, path):
    connection = HTTPSConnection(f"{name}.home.joaogabriel.org", timeout=3)
    try:
        connection.request("GET", path)
        return connection.getresponse().status == 200
    except (OSError, HTTPException):
        return False
    finally:
        connection.close()


def is_ssh_online():
    connection = HTTPConnection("127.0.0.1", 22501, timeout=3)
    try:
        connection.request("GET", "/ready")
        if connection.getresponse().status != 200:
            return False
        with socket.create_connection(("127.0.0.1", 22), timeout=3) as ssh:
            return ssh.recv(256).startswith(b"SSH-")
    except (OSError, HTTPException):
        return False
    finally:
        connection.close()


def monitor():
    output = Path("/status/status.json")
    temporary = output.with_suffix(".tmp")
    with ThreadPoolExecutor(max_workers=len(SERVICES)) as executor:
        while True:
            checks = {}
            for name, path in SERVICES.items():
                checks[name] = executor.submit(is_online, name, path)
                # Keep the DNS burst within the AdGuard limit shared by the LAN.
                time.sleep(0.25)
            checks["ssh"] = executor.submit(is_ssh_online)
            statuses = {name: check.result() for name, check in checks.items()}
            temporary.write_text(json.dumps({"checkedAt": int(time.time()), "services": statuses}))
            temporary.replace(output)
            time.sleep(30)


if __name__ == "__main__":
    monitor()
