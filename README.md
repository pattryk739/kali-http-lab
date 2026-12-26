Kali HTTP Lab

«A Python-based HTTP API and security utilities project built with Kali Linux and Kali NetHunter Rootless.»

---

01 | Features

- HTTP API with "GET", "POST" and "DELETE".
- Health-check endpoint.
- JSON validation and request size limits.
- Persistent JSON data storage.
- Command-line API client.
- SHA-256 file integrity checker.
- HTTP request logging.
- Log analyzer with JSON reports.
- Automated unit tests.

---

02 | Project Structure

- "server.py" — HTTP API server.
- "client.py" — command-line API client.
- "integrity.py" — SHA-256 checker.
- "log_analyzer.py" — HTTP log analyzer.
- "tests/" — automated tests.
- "data/" — persistent application data.

---

03 | Requirements

- Python 3
- Kali Linux or another Linux distribution.
- No external Python packages required.

---

04 | Usage

▶ Start the server

python3 server.py

API address

"http://127.0.0.1:8080"

API Client

python3 client.py health
python3 client.py get
python3 client.py set --status modified --value 999
python3 client.py reset

SHA-256

python3 integrity.py hash README.md
python3 integrity.py check README.md YOUR_SHA256_HASH

Log Analysis

python3 log_analyzer.py
python3 log_analyzer.py --json

Tests

python3 -m unittest discover -s tests -t . -v

---

05 | Security

The server binds to "127.0.0.1" and is intended for local educational testing.

It is not designed for production use and does not implement authentication or encryption.

---

06 | License

This project is licensed under the MIT License. See the "LICENSE" file for details.