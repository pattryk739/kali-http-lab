import unittest
import tempfile
from pathlib import Path
import json
import threading
import urllib.request
import urllib.error

import server


class APITests(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.httpd = server.HTTPServer(
            ("127.0.0.1", 0), server.Handler
        )
        cls.port = cls.httpd.server_address[1]
        cls.thread = threading.Thread(
            target=cls.httpd.serve_forever,
            daemon=True
        )
        cls.thread.start()
        cls.url = f"http://127.0.0.1:{cls.port}"

    @classmethod
    def tearDownClass(cls):
        cls.httpd.shutdown()
        cls.httpd.server_close()
        cls.thread.join()

    def setUp(self):
        server.data = server.original.copy()

    def request(self, method, path="/", body=None, content_type=None):
        headers = {}
        if content_type:
            headers["Content-Type"] = content_type

        req = urllib.request.Request(
            self.url + path,
            data=body,
            headers=headers,
            method=method
        )

        try:
            response = urllib.request.urlopen(req)
        except urllib.error.HTTPError as error:
            response = error

        return response.code, response.read()

    def test_get(self):
        status, body = self.request("GET")
        self.assertEqual(status, 200)
        self.assertEqual(json.loads(body), server.original)

    def test_post(self):
        payload = json.dumps(
            {"status": "test", "value": 999}
        ).encode()

        status, body = self.request(
            "POST", body=payload,
            content_type="application/json"
        )

        self.assertEqual(status, 200)
        self.assertEqual(server.data["value"], 999)

    def test_delete(self):
        server.data = {"status": "test", "value": 999}

        status, body = self.request("DELETE")

        self.assertEqual(status, 200)
        self.assertEqual(server.data, server.original)

    def test_invalid_json(self):
        status, body = self.request(
            "POST", body=b'{"status":',
            content_type="application/json"
        )
        self.assertEqual(status, 400)

    def test_not_found(self):
        status, body = self.request("GET", "/unknown")
        self.assertEqual(status, 404)

    def test_wrong_content_type(self):
        status, body = self.request(
            "POST", body=b"test",
            content_type="text/plain"
        )
        self.assertEqual(status, 415)

    def test_payload_too_large(self):
        payload = b"x" * 5000

        status, body = self.request(
            "POST", body=payload,
            content_type="application/json"
        )
        self.assertEqual(status, 413)


    def test_rejects_missing_field(self):
        payload = json.dumps({"status": "test"}).encode()
        status, body = self.request(
            "POST", body=payload,
            content_type="application/json"
        )
        self.assertEqual(status, 400)

    def test_rejects_extra_field(self):
        payload = json.dumps({
            "status": "test",
            "value": 100,
            "extra": "data"
        }).encode()
        status, body = self.request(
            "POST", body=payload,
            content_type="application/json"
        )
        self.assertEqual(status, 400)

    def test_rejects_empty_status(self):
        payload = json.dumps({
            "status": "   ",
            "value": 100
        }).encode()
        status, body = self.request(
            "POST", body=payload,
            content_type="application/json"
        )
        self.assertEqual(status, 400)

    def test_rejects_string_value(self):
        payload = json.dumps({
            "status": "test",
            "value": "100"
        }).encode()
        status, body = self.request(
            "POST", body=payload,
            content_type="application/json"
        )
        self.assertEqual(status, 400)

    def test_rejects_boolean_value(self):
        payload = json.dumps({
            "status": "test",
            "value": True
        }).encode()
        status, body = self.request(
            "POST", body=payload,
            content_type="application/json"
        )
        self.assertEqual(status, 400)


    def test_health(self):
        status, body = self.request("GET", "/health")
        self.assertEqual(status, 200)
        result = json.loads(body)
        self.assertEqual(result["status"], "ok")
        self.assertEqual(result["service"], "kali-http-lab")

    def test_persistent_save_and_load(self):
        old_file = server.DATA_FILE
        old_data = server.data

        try:
            with tempfile.TemporaryDirectory() as directory:
                server.DATA_FILE = Path(directory) / "state.json"
                expected = {"status": "saved", "value": 321}
                server.data = expected.copy()
                server.save_data()
                server.data = server.original.copy()

                self.assertEqual(server.load_data(), expected)
        finally:
            server.DATA_FILE = old_file
            server.data = old_data

    def test_corrupted_data_file(self):
        old_file = server.DATA_FILE

        try:
            with tempfile.TemporaryDirectory() as directory:
                server.DATA_FILE = Path(directory) / "state.json"
                server.DATA_FILE.write_text("{broken", encoding="utf-8")

                self.assertEqual(server.load_data(), server.original)
        finally:
            server.DATA_FILE = old_file


if __name__ == "__main__":
    unittest.main()
