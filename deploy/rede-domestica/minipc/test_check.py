import unittest
from http.server import BaseHTTPRequestHandler, HTTPServer
from threading import Thread

from check import is_online


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(int(self.path[1:]))
        self.end_headers()

    def log_message(self, *args):
        pass


class StatusTest(unittest.TestCase):
    def test_checks_http_without_following_redirects(self):
        with HTTPServer(("127.0.0.1", 0), Handler) as server:
            thread = Thread(target=server.serve_forever)
            thread.start()
            try:
                for status, expected in ((200, True), (302, False), (503, False)):
                    with self.subTest(status=status):
                        service = ("test", ("127.0.0.1", server.server_port, f"/{status}"))
                        self.assertIs(is_online(service), expected)
            finally:
                server.shutdown()
                thread.join()


if __name__ == "__main__":
    unittest.main()
