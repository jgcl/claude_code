import re
import socket
import sys
from pathlib import Path

import dbus
from dbus.mainloop.glib import DBusGMainLoop
from gi.repository import GLib

AVAHI = "org.freedesktop.Avahi"
IPV4 = 0
NO_REVERSE = 16
ENTRY_ESTABLISHED = 2
ENTRY_ERRORS = (3, 4)


def publish(interface):
    rules = Path(__file__).resolve().parents[1] / "adguard-rewrites.txt"
    records = re.findall(
        r"^\|([a-z0-9-]+\.local)\|\$client=[^,]+,dnsrewrite=([0-9.]+)$",
        rules.read_text(),
        re.MULTILINE,
    )
    if not records or len(records) != len(dict(records)):
        raise ValueError("Esperava uma regra DNS por nome .local")

    DBusGMainLoop(set_as_default=True)
    bus = dbus.SystemBus()
    server = dbus.Interface(bus.get_object(AVAHI, "/"), f"{AVAHI}.Server")
    group = dbus.Interface(bus.get_object(AVAHI, server.EntryGroupNew()), f"{AVAHI}.EntryGroup")
    interface_index = socket.if_nametoindex(interface)
    loop = GLib.MainLoop()

    def state_changed(state, error):
        if state == ENTRY_ESTABLISHED:
            print(f"{len(records)} nomes .local anunciados em {interface}", flush=True)
        if state in ENTRY_ERRORS:
            print(f"Falha no registro mDNS em {interface}: {error}", file=sys.stderr, flush=True)
            loop.quit()

    group.connect_to_signal("StateChanged", state_changed)
    for name, address in records:
        # Os aliases compartilham o IP do MiniPC e seu PTR original.
        group.AddAddress(interface_index, IPV4, NO_REVERSE, name, address)
    group.Commit()
    loop.run()
    return 1


if __name__ == "__main__":
    sys.exit(publish(sys.argv[1]))
