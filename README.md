Kali HTTP Lab

A Python-based HTTP API and security utilities project built with Kali Linux and Kali NetHunter Rootless.

Features

- HTTP API with GET, POST and DELETE methods.
- Health-check endpoint.
- JSON validation and request size limits.
- Persistent JSON data storage.
- Command-line API client.
- SHA-256 file integrity checker.
- HTTP request logging.
- Log analyzer with JSON reports.
- 25 automated unit tests.
- GitHub Actions continuous integration.

Project Structure

kali-http-lab/
├── .github/
│   └── workflows/
│       └── tests.yml
├── data/
│   └── .gitkeep
├── tests/
│   ├── __init__.py
│   ├── test_integrity.py
│   ├── test_log_analyzer.py
│   └── test_server.py
├── .gitignore
├── LICENSE
├── README.md
├── client.py
├── integrity.py
├── log_analyzer.py
└── server.py

Requirements

- Python 3.
- Kali Linux or another Linux distribution.
- Git (for cloning the repository).
- No external Python packages required.

Installation and Setup

1. Install required tools

On Debian-based Linux distributions:

sudo apt update
sudo apt install python3 git

If Python 3 and Git are already installed, this step can be skipped.

2. Clone the repository

git clone https://github.com/pattryk739/kali-http-lab.git

3. Enter the project directory

cd kali-http-lab

Usage

1. Start the HTTP server

In the first terminal:

python3 server.py

The server listens locally at:

http://127.0.0.1:8080

2. Use the API client

Open a second terminal and enter the project directory.

Check server availability:

python3 client.py health

Retrieve current data:

python3 client.py get

Update stored data:

python3 client.py set --status modified --value 999

Restore default data:

python3 client.py reset

API Endpoints

Method| Endpoint| Description
GET| "/"| Retrieve stored data
POST| "/"| Update stored data
DELETE| "/"| Reset stored data
GET| "/health"| Check server status

3. SHA-256 File Integrity Checker

Calculate a file hash:

python3 integrity.py hash README.md

Verify file integrity:

python3 integrity.py check README.md YOUR_SHA256_HASH

Replace "YOUR_SHA256_HASH" with the actual SHA-256 hash.

4. HTTP Log Analysis

Analyze request logs:

python3 log_analyzer.py

Generate a JSON report:

python3 log_analyzer.py --json

5. Run Automated Tests

python3 -m unittest discover -s tests -t . -v

The project includes 25 automated unit tests.

GitHub Actions automatically runs the test suite with Python 3.11, 3.12 and 3.13.

Security

- The HTTP server binds to "127.0.0.1" and is intended for local educational testing.
- JSON input validation and request size limits are implemented.
- File integrity can be checked using SHA-256.
- HTTP requests are logged for analysis.

This project is not designed for production use. It does not implement authentication or HTTPS encryption.

License

This project is licensed under the MIT License. See the "LICENSE" (LICENSE) file for details.