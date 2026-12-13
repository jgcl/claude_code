from contextlib import redirect_stdout
import io
import json
from pathlib import Path
import runpy
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from unittest.mock import patch


main = runpy.run_path(str(Path(__file__).with_name("minipc-wifi-clientes.py")))["main"]


class MinipcWifiClientesTest(unittest.TestCase):
    def test_lista_estacoes_ativas_sem_confundir_concessoes_com_conexoes(self):
        interfaces = "\tInterface wlp3s0\n\t\ttype managed\n\tInterface wlap0\n\t\tssid Teste\n\t\ttype AP\n"
        stations = (
            "Station 02:00:00:00:00:01 (on wlap0)\n\tauthorized:\tyes\n\tsignal avg:\t-42 dBm\n"
            "Station 02:00:00:00:00:02 (on wlap0)\n\tauthorized:\tno\n"
            "Station 02:00:00:00:00:03 (on wlap0)\n\tauthorized:\tyes\n"
        )
        leases = (
            "300 02:00:00:00:00:01 10.42.0.20 celular *\n"
            "300 02:00:00:00:00:04 10.42.0.21 desconectado *\n"
            "100 02:00:00:00:00:03 10.42.0.22 expirado *\n"
        )
        output = io.StringIO()
        with (
            patch("subprocess.run", side_effect=[SimpleNamespace(stdout=text) for text in (interfaces, stations)]) as run,
            patch("pathlib.Path.read_text", return_value=leases),
            patch("time.time", return_value=200),
            redirect_stdout(output),
        ):
            main([])
        self.assertEqual(run.call_args.args[0], ["iw", "dev", "wlap0", "station", "dump"])
        result = output.getvalue()
        for expected in ("wlap0 (Teste) — 2", "10.42.0.20", "celular", "-42 dBm", "02:00:00:00:00:03"):
            self.assertIn(expected, result)
        for unexpected in ("02:00:00:00:00:02", "desconectado", "expirado"):
            self.assertNotIn(unexpected, result)

    def test_exporta_canal_e_clientes_em_json(self):
        interfaces = (
            "phy#0\n\tInterface wlap0\n\t\tssid Teste\n\t\ttype AP\n"
            "\t\tchannel 149 (5745 MHz), width: 80 MHz, center1: 5775 MHz\n"
            "\tUnnamed/non-netdev interface\n\t\ttype P2P-device\n"
        )
        station = "Station 02:00:00:00:00:01 (on wlap0)\n\tauthorized:\tyes\n\tsignal avg:\t-42 dBm\n"
        with TemporaryDirectory() as directory:
            path = Path(directory) / "wifi.json"
            with (
                patch("subprocess.run", side_effect=[SimpleNamespace(stdout=text) for text in (interfaces, station)]),
                patch("pathlib.Path.read_text", return_value="300 02:00:00:00:00:01 10.42.0.20 celular *\n"),
                patch("time.time", return_value=200),
            ):
                main(["--json", str(path)])
            self.assertEqual(json.loads(path.read_text()), {
                "checkedAt": 200,
                "accessPoints": [{
                    "interface": "wlap0", "ssid": "Teste", "channel": 149, "frequencyMhz": 5745,
                    "clients": [{"mac": "02:00:00:00:00:01", "ipv4": "10.42.0.20", "name": "celular", "signal": "-42 dBm"}],
                }],
            })
            self.assertEqual(list(Path(directory).iterdir()), [path])
