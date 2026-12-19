import unittest
from unittest.mock import patch

from check import is_online, is_ssh_online


class StatusTest(unittest.TestCase):
    @patch("check.HTTPSConnection")
    def test_checks_http_without_following_redirects(self, https):
        for status, expected in ((200, True), (302, False), (503, False)):
            with self.subTest(status=status):
                https.return_value.getresponse.return_value.status = status
                self.assertIs(is_online("test", "/login.asp"), expected)
                https.assert_called_with("test.home.joaogabriel.org", timeout=3)
                https.return_value.request.assert_called_with("GET", "/login.asp")

    @patch("check.socket.create_connection")
    @patch("check.HTTPConnection")
    def test_ssh_requires_ready_tunnel_and_ssh_banner(self, http, connect):
        response = http.return_value.getresponse.return_value
        ssh = connect.return_value.__enter__.return_value
        response.status = 503
        self.assertFalse(is_ssh_online())
        connect.assert_not_called()

        response.status = 200
        for banner, expected in ((b"SSH-2.0-OpenSSH", True), (b"HTTP/1.1", False)):
            with self.subTest(banner=banner):
                ssh.recv.return_value = banner
                self.assertIs(is_ssh_online(), expected)
        http.assert_called_with("127.0.0.1", 22501, timeout=3)
        connect.assert_called_with(("127.0.0.1", 22), timeout=3)


if __name__ == "__main__":
    unittest.main()
