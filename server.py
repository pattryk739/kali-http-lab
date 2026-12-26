from http.server import HTTPServer, BaseHTTPRequestHandler
import json
import logging
from pathlib import Path

HOST = "127.0.0.1"
PORT = 8080
MAX_BODY_SIZE = 4096

logging.basicConfig(
    filename="requests.log",
    level=logging.INFO,
    format="%(asctime)s | %(message)s",
    encoding="utf-8"
)

original = {"status": "oryginalny", "value": 100}
DATA_FILE = Path(__file__).parent / "data" / "state.json"


def load_data():
    try:
        loaded = json.loads(DATA_FILE.read_text(encoding="utf-8"))
        if (
            isinstance(loaded, dict)
            and set(loaded) == {"status", "value"}
            and isinstance(loaded["status"], str)
            and loaded["status"].strip()
            and isinstance(loaded["value"], int)
            and not isinstance(loaded["value"], bool)
        ):
            return loaded
    except (OSError, json.JSONDecodeError):
        pass
    return original.copy()


def save_data():
    DATA_FILE.parent.mkdir(parents=True, exist_ok=True)
    temporary_file = DATA_FILE.with_suffix(".tmp")
    temporary_file.write_text(
        json.dumps(data, ensure_ascii=False, indent=4),
        encoding="utf-8"
    )
    temporary_file.replace(DATA_FILE)


data = load_data()


class Handler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        logging.info(
            "%s | %s",
            self.client_address[0],
            format % args
        )

    def send_json(self, result, status=200):
        body = json.dumps(result, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path == "/health":
            return self.send_json({
                "status": "ok",
                "service": "kali-http-lab"
            })

        if self.path != "/":
            return self.send_json({"error": "Not found"}, 404)

        self.send_json(data)

    def do_POST(self):
        global data

        if self.path != "/":
            return self.send_json({"error": "Not found"}, 404)

        content_type = self.headers.get("Content-Type", "")
        if content_type.split(";")[0].strip().lower() != "application/json":
            return self.send_json({"error": "JSON required"}, 415)

        try:
            length = int(self.headers.get("Content-Length", "0"))
        except ValueError:
            return self.send_json({"error": "Invalid Content-Length"}, 400)

        if length <= 0:
            return self.send_json({"error": "Empty request body"}, 400)

        if length > MAX_BODY_SIZE:
            return self.send_json({"error": "Request too large"}, 413)

        try:
            new_data = json.loads(self.rfile.read(length))
        except (json.JSONDecodeError, UnicodeDecodeError):
            return self.send_json({"error": "Invalid JSON"}, 400)

        if not isinstance(new_data, dict):
            return self.send_json({"error": "JSON object required"}, 400)

        if set(new_data) != {"status", "value"}:
            return self.send_json(
                {"error": "JSON must contain exactly status and value"}, 400
            )

        if not isinstance(new_data["status"], str) or not new_data["status"].strip():
            return self.send_json(
                {"error": "status must be a non-empty string"}, 400
            )

        if isinstance(new_data["value"], bool) or not isinstance(new_data["value"], int):
            return self.send_json(
                {"error": "value must be an integer"}, 400
            )

        new_data["status"] = new_data["status"].strip()
        data = new_data
        save_data()
        self.send_json({"message": "Dane zmienione", "data": data})

    def do_DELETE(self):
        global data

        if self.path != "/":
            return self.send_json({"error": "Not found"}, 404)

        data = original.copy()
        save_data()
        self.send_json({"message": "Przywrócono dane", "data": data})


if __name__ == "__main__":
    HTTPServer((HOST, PORT), Handler).serve_forever()
