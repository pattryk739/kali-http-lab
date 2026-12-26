import argparse
import json
import re
from collections import Counter
from datetime import datetime
from pathlib import Path

LOG_PATTERN = re.compile(
    r'^(\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2},\d{3})'
    r' \| (\S+) \| "([A-Z]+) (\S+) HTTP/([^"]+)" (\d{3}) (\S+)$'
)


def parse_log_line(line):
    match = LOG_PATTERN.fullmatch(line.strip())

    if not match:
        return None

    timestamp, ip, method, path, version, status, size = match.groups()

    try:
        datetime.strptime(timestamp, "%Y-%m-%d %H:%M:%S,%f")
    except ValueError:
        return None

    return {
        "timestamp": timestamp,
        "ip": ip,
        "method": method,
        "path": path,
        "version": version,
        "status": int(status),
        "size": size
    }


def analyze_log(log_path, top=5):
    methods = Counter()
    statuses = Counter()
    paths = Counter()
    addresses = set()

    total = 0
    errors = 0
    malformed = 0

    with Path(log_path).open(encoding="utf-8") as file:
        for line in file:
            entry = parse_log_line(line)

            if entry is None:
                malformed += 1
                continue

            total += 1
            methods[entry["method"]] += 1
            statuses[str(entry["status"])] += 1
            paths[entry["path"]] += 1
            addresses.add(entry["ip"])

            if entry["status"] >= 400:
                errors += 1

    return {
        "total_requests": total,
        "errors": errors,
        "unique_ips": len(addresses),
        "methods": dict(sorted(methods.items())),
        "statuses": dict(sorted(statuses.items())),
        "top_paths": [
            {"path": path, "count": count}
            for path, count in paths.most_common(top)
        ],
        "malformed_lines": malformed
    }


def main():
    parser = argparse.ArgumentParser(
        description="HTTP server log analyzer"
    )
    parser.add_argument(
        "log_file",
        nargs="?",
        type=Path,
        default=Path("requests.log")
    )
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()

    try:
        report = analyze_log(args.log_file)
    except OSError as error:
        print(f"File error: {error}")
        return 1

    if args.json:
        print(json.dumps(report, indent=4))
        return 0

    print("=== HTTP LOG ANALYSIS ===")
    print(f"Total requests: {report['total_requests']}")
    print(f"Errors (4xx/5xx): {report['errors']}")
    print(f"Unique client IPs: {report['unique_ips']}")
    print(f"Malformed lines: {report['malformed_lines']}")
    print("\nMethods:", report["methods"])
    print("HTTP statuses:", report["statuses"])
    print("Most requested paths:", report["top_paths"])

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
