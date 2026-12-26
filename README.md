Kali HTTP Lab

A local HTTP server laboratory built with Python and Kali Linux. Demonstrates HTTP methods, JSON data handling and API testing with curl.

About the Project

This project was created for educational purposes to explore HTTP communication between a client and a server.

It demonstrates how a simple HTTP server can receive requests, process JSON data and return responses.

The server runs locally and is accessible only through "127.0.0.1".

Features

- Local HTTP server built with Python.
- HTTP GET – retrieve stored data.
- HTTP POST – update stored JSON data.
- HTTP DELETE – restore original data.
- JSON request and response handling.
- API testing using curl.

Technologies Used

- Kali Linux
- Python 3
- HTTP
- JSON
- curl

Requirements

- Python 3
- curl

Installation

Clone the repository:

git clone https://github.com/YOUR-USERNAME/kali-http-lab.git

Enter the project directory:

cd kali-http-lab

Usage

Start the server:

python3 server.py

The server will be available at:

http://127.0.0.1:8080

GET – Retrieve Data

curl http://127.0.0.1:8080

POST – Update Data

curl -X POST http://127.0.0.1:8080 \
-H "Content-Type: application/json" \
-d '{"status":"modified","value":999}'

DELETE – Restore Original Data

curl -X DELETE http://127.0.0.1:8080

Example Response

{
  "status": "oryginalny",
  "value": 100
}

Learning Objectives

- Understanding HTTP request and response structure.
- Learning how REST-style API methods work.
- Working with JSON data in Python.
- Testing local services using command-line tools.
- Understanding basic client-server communication.

Security Notice

This project is intended for educational purposes and local testing only. The server binds to "127.0.0.1" and is not designed for production use.

Author

Created as a personal learning project focused on Python, Linux, networking and cybersecurity.
