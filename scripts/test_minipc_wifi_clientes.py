from contextlib import redirect_stdout
import io
from pathlib import Path
import runpy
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
            main()
        self.assertEqual(run.call_args.args[0], ["iw", "dev", "wlap0", "station", "dump"])
        result = output.getvalue()
        for expected in ("wlap0 (Teste) — 2", "10.42.0.20", "celular", "-42 dBm", "02:00:00:00:00:03"):
            self.assertIn(expected, result)
        for unexpected in ("02:00:00:00:00:02", "desconectado", "expirado"):
            self.assertNotIn(unexpected, result)
