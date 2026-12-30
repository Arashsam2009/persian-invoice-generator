import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class TestCli(unittest.TestCase):
    def test_generate_from_sample_json(self):
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp) / "invoice.html"
            result = subprocess.run(
                [
                    sys.executable,
                    str(ROOT / "generate_invoice.py"),
                    str(ROOT / "examples" / "invoice.json"),
                    "-o",
                    str(output),
                ],
                capture_output=True,
                text=True,
                cwd=ROOT,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            document = output.read_text(encoding="utf-8")
            self.assertIn('dir="rtl"', document)
            self.assertIn("فروشگاه نمونه", document)

    def test_invalid_json_returns_error(self):
        with tempfile.TemporaryDirectory() as tmp:
            bad = Path(tmp) / "bad.json"
            bad.write_text(json.dumps({"items": []}), encoding="utf-8")
            result = subprocess.run(
                [sys.executable, str(ROOT / "generate_invoice.py"), str(bad)],
                capture_output=True,
                text=True,
                cwd=ROOT,
            )
            self.assertEqual(result.returncode, 1)


if __name__ == "__main__":
    unittest.main()
