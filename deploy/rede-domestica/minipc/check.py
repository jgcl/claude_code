import json
import time
from concurrent.futures import ThreadPoolExecutor
from http.client import HTTPConnection, HTTPException
from pathlib import Path


SERVICES = {
    "grafana": ("grafana", 3000, "/api/health"),
    "adguard": ("adguardhome", 80, "/login.html"),
    "bufunfa": ("web", 80, "/healthz"),
    "jellyfin": ("jellyfin", 8096, "/health"),
    "seerr": ("seerr", 5055, "/api/v1/status"),
    "sonarr": ("sonarr", 8989, "/ping"),
    "radarr": ("radarr", 7878, "/ping"),
    "prowlarr": ("prowlarr", 9696, "/ping"),
    "qbittorrent": ("qbittorrent", 8082, "/"),
}


def is_online(service):
    name, (host, port, path) = service
    connection = HTTPConnection(host, port, timeout=3)
    try:
        connection.request("GET", path, headers={"Host": f"{name}.joaogabriel.org"})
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
            statuses = dict(zip(SERVICES, executor.map(is_online, SERVICES.items())))
            temporary.write_text(json.dumps({"checkedAt": int(time.time()), "services": statuses}))
            temporary.replace(output)
            time.sleep(30)


if __name__ == "__main__":
    monitor()
