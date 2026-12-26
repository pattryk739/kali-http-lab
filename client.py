import argparse
import json
import urllib.request
import urllib.error


def send_request(base_url, method, payload=None):
    body = None
    headers = {}

    if payload is not None:
        body = json.dumps(payload).encode("utf-8")
        headers["Content-Type"] = "application/json"

    request = urllib.request.Request(
        base_url,
        data=body,
        headers=headers,
        method=method
    )

    try:
        with urllib.request.urlopen(request, timeout=5) as response:
            result = json.loads(response.read().decode("utf-8"))
            print(json.dumps(result, indent=4, ensure_ascii=False))
            return 0

    except urllib.error.HTTPError as error:
        print(f"HTTP error: {error.code}")
        print(error.read().decode("utf-8", errors="replace"))
        return 1

    except urllib.error.URLError as error:
        print(f"Connection error: {error.reason}")
        return 1

    except (TimeoutError, json.JSONDecodeError) as error:
        print(f"Error: {error}")
        return 1


def main():
    parser = argparse.ArgumentParser(
        description="Command-line client for Kali HTTP Lab"
    )

    parser.add_argument(
        "--url",
        default="http://127.0.0.1:8080/",
        help="API address"
    )

    commands = parser.add_subparsers(dest="command", required=True)

    commands.add_parser("get", help="Retrieve current data")
    commands.add_parser("health", help="Check server availability")

    update = commands.add_parser("set", help="Update stored data")
    update.add_argument("--status", required=True)
    update.add_argument("--value", required=True, type=int)

    commands.add_parser("reset", help="Restore original data")

    args = parser.parse_args()

    if args.command == "health":
        url = args.url.rstrip("/") + "/health"
        return send_request(url, "GET")

    if args.command == "get":
        return send_request(args.url, "GET")

    if args.command == "set":
        payload = {
            "status": args.status,
            "value": args.value
        }
        return send_request(args.url, "POST", payload)

    if args.command == "reset":
        return send_request(args.url, "DELETE")

    return 1


if __name__ == "__main__":
    raise SystemExit(main())
