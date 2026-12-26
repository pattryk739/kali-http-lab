import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import log_analyzer


class LogAnalyzerTests(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.log_file = Path(self.temp_dir.name) / "test.log"

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_parse_valid_line(self):
        line = (
            '2026-12-26 14:42:43,044 | 127.0.0.1 | '
            '"GET / HTTP/1.1" 200 -'
        )
        result = log_analyzer.parse_log_line(line)

        self.assertEqual(result["method"], "GET")
        self.assertEqual(result["status"], 200)

    def test_parse_invalid_line(self):
        self.assertIsNone(
            log_analyzer.parse_log_line("invalid log entry")
        )

    def test_analyze_counts(self):
        self.log_file.write_text(
            '2026-12-26 14:42:43,044 | 127.0.0.1 | "GET / HTTP/1.1" 200 -\n'
            '2026-12-26 14:42:44,044 | 127.0.0.1 | "POST / HTTP/1.1" 400 -\n'
            '2026-12-26 14:42:45,044 | 192.168.1.5 | "GET /health HTTP/1.1" 200 -\n'
            'invalid line\n',
            encoding="utf-8"
        )

        report = log_analyzer.analyze_log(self.log_file)

        self.assertEqual(report["total_requests"], 3)
        self.assertEqual(report["errors"], 1)
        self.assertEqual(report["unique_ips"], 2)
        self.assertEqual(report["malformed_lines"], 1)
        self.assertEqual(report["methods"]["GET"], 2)

    def test_cli_json_output(self):
        self.log_file.write_text(
            '2026-12-26 14:42:43,044 | 127.0.0.1 | "GET / HTTP/1.1" 200 -\n',
            encoding="utf-8"
        )

        result = subprocess.run(
            [sys.executable, "log_analyzer.py",
             str(self.log_file), "--json"],
            capture_output=True,
            text=True
        )

        self.assertEqual(result.returncode, 0)
        report = json.loads(result.stdout)
        self.assertEqual(report["total_requests"], 1)

    def test_missing_file(self):
        result = subprocess.run(
            [sys.executable, "log_analyzer.py",
             str(self.log_file)],
            capture_output=True,
            text=True
        )

        self.assertEqual(result.returncode, 1)
        self.assertIn("File error", result.stdout)


if __name__ == "__main__":
    unittest.main()
