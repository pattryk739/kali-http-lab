import hashlib
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import integrity


class IntegrityTests(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.file_path = Path(self.temp_dir.name) / "sample.txt"
        self.file_path.write_bytes(b"Kali HTTP Lab test")

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_calculate_sha256(self):
        expected = hashlib.sha256(b"Kali HTTP Lab test").hexdigest()
        self.assertEqual(integrity.calculate_sha256(self.file_path), expected)

    def test_cli_hash(self):
        result = subprocess.run(
            [sys.executable, "integrity.py", "hash", str(self.file_path)],
            capture_output=True,
            text=True
        )
        self.assertEqual(result.returncode, 0)
        self.assertIn("SHA-256:", result.stdout)

    def test_cli_valid_file(self):
        expected = integrity.calculate_sha256(self.file_path)
        result = subprocess.run(
            [sys.executable, "integrity.py", "check",
             str(self.file_path), expected],
            capture_output=True,
            text=True
        )
        self.assertEqual(result.returncode, 0)
        self.assertIn("integrity verified", result.stdout)

    def test_cli_detects_changed_file(self):
        expected = integrity.calculate_sha256(self.file_path)
        self.file_path.write_bytes(b"Changed content")

        result = subprocess.run(
            [sys.executable, "integrity.py", "check",
             str(self.file_path), expected],
            capture_output=True,
            text=True
        )
        self.assertEqual(result.returncode, 1)
        self.assertIn("file has changed", result.stdout)

    def test_cli_rejects_invalid_hash(self):
        result = subprocess.run(
            [sys.executable, "integrity.py", "check",
             str(self.file_path), "invalid"],
            capture_output=True,
            text=True
        )
        self.assertEqual(result.returncode, 1)
        self.assertIn("invalid SHA-256 hash", result.stdout)


if __name__ == "__main__":
    unittest.main()
