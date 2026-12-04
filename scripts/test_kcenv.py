import runpy
from pathlib import Path
from subprocess import CompletedProcess
import unittest
from unittest.mock import patch


kcenv = runpy.run_path(str(Path(__file__).with_name("kcenv")))


class LinuxKeyringTest(unittest.TestCase):
    def test_stores_via_stdin_and_reads_without_a_terminal(self):
        service, account, value = "kcenv:/project", "API_TOKEN", "fake token\nsecond line"
        with patch("sys.platform", "linux"), patch("subprocess.run") as run:
            run.return_value = CompletedProcess([], 0, stdout="", stderr="")
            kcenv["kc_set"](service, account, value)
            run.assert_called_once_with(
                ["secret-tool", "store", "--label", f"{service}: {account}",
                 "service", service, "account", account],
                input=value, capture_output=True, text=True,
            )
            run.reset_mock()
            run.return_value = CompletedProcess([], 0, stdout=value, stderr="")
            self.assertEqual(kcenv["kc_get"](service, account), value)
            run.assert_called_once_with(
                ["secret-tool", "lookup", "service", service, "account", account],
                input=None, capture_output=True, text=True,
            )
            run.return_value = CompletedProcess([], 1, stdout="", stderr="")
            self.assertIsNone(kcenv["kc_get"](service, account))
            run.return_value.stderr = "Secret Service unavailable"
            with self.assertRaisesRegex(RuntimeError, "Secret Service"):
                kcenv["kc_get"](service, account)


if __name__ == "__main__":
    unittest.main()
