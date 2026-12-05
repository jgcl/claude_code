from contextlib import redirect_stdout
import io
import json
from pathlib import Path
import runpy
import subprocess
import tempfile
import unittest
from unittest.mock import patch


main = runpy.run_path(str(Path(__file__).with_name("salvar-roteador.py")))["main"]


class SalvarRoteadorTest(unittest.TestCase):
    def test_entrega_credenciais_do_modem_ao_kcenv_apenas_por_stdin(self):
        ip, usuario, senha = "192.0.2.1", "usuário de teste", ' senha "de teste" \\ '
        stdout = io.StringIO()
        with (
            tempfile.TemporaryDirectory() as home,
            patch("pathlib.Path.home", return_value=Path(home)),
            patch("builtins.input", side_effect=["vivo", "1"]),
            patch("getpass.getpass", side_effect=[ip, usuario, senha]),
            patch("subprocess.run") as run,
            redirect_stdout(stdout),
        ):
            main([])
            arquivo = Path(home) / ".config/kcenv/roteadores/vivo/.env"
            self.assertEqual(arquivo.read_text(), "")
            self.assertEqual(arquivo.stat().st_mode & 0o777, 0o600)
            args, kwargs = run.call_args
            self.assertEqual(args, (["kcenv", "add", str(arquivo), "ROTEADOR_CREDENCIAIS"],))
            self.assertEqual(json.loads(kwargs["input"]), {"ip": ip, "usuario": usuario, "senha": senha})
            self.assertEqual(kwargs["stdout"], subprocess.DEVNULL)
            self.assertEqual(kwargs["stderr"], subprocess.DEVNULL)
        self.assertEqual(stdout.getvalue(), "Credenciais salvas no chaveiro (vivo · Modem).\n")

    def test_wifi_usa_arquivo_e_chave_separados_do_modem(self):
        ssid, senha = "Rede de teste", "senha de teste"
        stdout = io.StringIO()
        with (
            tempfile.TemporaryDirectory() as home,
            patch("pathlib.Path.home", return_value=Path(home)),
            patch("builtins.input", return_value="2"),
            patch("getpass.getpass", side_effect=[ssid, senha]),
            patch("subprocess.run") as run,
            redirect_stdout(stdout),
        ):
            pasta = Path(home) / ".config/kcenv/roteadores/goin"
            pasta.mkdir(parents=True)
            modem = pasta / ".env"
            modem.write_text("ROTEADOR_CREDENCIAIS=\n")

            main(["goin"])

            wifi = pasta / "wifi.env"
            self.assertEqual(modem.read_text(), "ROTEADOR_CREDENCIAIS=\n")
            self.assertEqual(wifi.read_text(), "")
            args, kwargs = run.call_args
            self.assertEqual(args, (["kcenv", "add", str(wifi), "ROTEADOR_WIFI_CREDENCIAIS"],))
            self.assertEqual(json.loads(kwargs["input"]), {"ssid": ssid, "senha": senha})
            self.assertEqual(kwargs["stdout"], subprocess.DEVNULL)
            self.assertEqual(kwargs["stderr"], subprocess.DEVNULL)
        self.assertEqual(stdout.getvalue(), "Credenciais salvas no chaveiro (goin · Wi-Fi).\n")


if __name__ == "__main__":
    unittest.main()
