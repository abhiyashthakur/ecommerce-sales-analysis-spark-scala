import http.client
import threading
import unittest
from http.server import ThreadingHTTPServer

from panel.server import PanelHandler, state


class PanelHandlerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), PanelHandler)
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join(timeout=2)

    def request(self, method, path, headers=None, body=None):
        connection = http.client.HTTPConnection("127.0.0.1", self.server.server_port)
        connection.request(method, path, body=body, headers=headers or {})
        response = connection.getresponse()
        payload = response.read()
        connection.close()
        return response.status, payload

    def test_status_returns_current_run_state(self):
        status, payload = self.request("GET", "/status")

        self.assertEqual(status, 200)
        self.assertIn(b'"running": false', payload)

    def test_run_rejects_cross_origin_request(self):
        status, _ = self.request(
            "POST",
            "/run",
            headers={
                "Origin": "https://attacker.example",
                "X-Panel-Request": "1",
                "Content-Length": "0",
            },
        )

        self.assertEqual(status, 403)
        self.assertFalse(state["running"])

    def test_run_requires_panel_request_header(self):
        status, _ = self.request(
            "POST",
            "/run",
            headers={
                "Origin": "https://marketday-store.centralindia.cloudapp.azure.com",
                "Content-Length": "0",
            },
        )

        self.assertEqual(status, 403)
        self.assertFalse(state["running"])

    def test_run_rejects_request_body(self):
        status, _ = self.request(
            "POST",
            "/run",
            headers={
                "Origin": "https://marketday-store.centralindia.cloudapp.azure.com",
                "X-Panel-Request": "1",
                "Content-Length": "1",
            },
            body=b"x",
        )

        self.assertEqual(status, 400)
        self.assertFalse(state["running"])


if __name__ == "__main__":
    unittest.main()
