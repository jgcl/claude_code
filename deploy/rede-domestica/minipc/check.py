import json
import time
from concurrent.futures import ThreadPoolExecutor
from http.client import HTTPSConnection, HTTPException
from pathlib import Path


SERVICES = {
    "minipc": "/",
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
            statuses = {name: check.result() for name, check in checks.items()}
            temporary.write_text(json.dumps({"checkedAt": int(time.time()), "services": statuses}))
            temporary.replace(output)
            time.sleep(30)


if __name__ == "__main__":
    monitor()
