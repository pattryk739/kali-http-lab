import argparse
import hashlib
import hmac
from pathlib import Path


def calculate_sha256(file_path):
    digest = hashlib.sha256()

    with file_path.open("rb") as file:
        for chunk in iter(lambda: file.read(65536), b""):
            digest.update(chunk)

    return digest.hexdigest()


def main():
    parser = argparse.ArgumentParser(
        description="SHA-256 file integrity checker"
    )

    commands = parser.add_subparsers(dest="command", required=True)

    hash_command = commands.add_parser("hash")
    hash_command.add_argument("file", type=Path)

    check_command = commands.add_parser("check")
    check_command.add_argument("file", type=Path)
    check_command.add_argument("expected_hash")

    args = parser.parse_args()

    try:
        actual_hash = calculate_sha256(args.file)
    except OSError as error:
        print(f"File error: {error}")
        return 1

    if args.command == "hash":
        print(f"SHA-256: {actual_hash}")
        return 0

    expected = args.expected_hash.lower()

    if len(expected) != 64 or any(
        char not in "0123456789abcdef" for char in expected
    ):
        print("Error: invalid SHA-256 hash")
        return 1

    if hmac.compare_digest(actual_hash, expected):
        print("OK: file integrity verified")
        return 0

    print("WARNING: file has changed!")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
