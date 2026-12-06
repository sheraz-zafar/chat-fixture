import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from chat_fixture import fixture

HERE = Path(__file__).resolve().parent


class FixtureTests(unittest.TestCase):
    def test_shapes_and_aliases(self):
        result = fixture((HERE / "synthetic-chat.txt").read_text())
        self.assertEqual(result["participants"], 2)
        self.assertEqual([row["actor"] for row in result["records"]],
                         [None, "person-1", "person-2", "person-1"])
        self.assertEqual([row["line_count"] for row in result["records"]], [1, 2, 1, 1])

    def test_sensitive_literals_do_not_survive(self):
        output = json.dumps(fixture((HERE / "synthetic-chat.txt").read_text()))
        for literal in ("Mira", "Jules", "example.invalid", "555-0100",
                        "invoice-synthetic.pdf", "17:06", "12/6/26", "Confirmed"):
            self.assertNotIn(literal, output)

    def test_bidi_handling(self):
        result = fixture("\ufeff[06/12/2026, 4:51:00\u202fPM] \u200eLee: Done")
        self.assertEqual(result["participants"], 1)

    def test_no_records_fails(self):
        with self.assertRaises(ValueError):
            fixture("this is a private line")

    def test_prefix_ignored(self):
        result = fixture("private prefix\n\n6.12.26 09:10 - Pat: hi")
        self.assertEqual(result["ignored_prefix_lines"], 1)
        self.assertNotIn("prefix\n", json.dumps(result))

    def test_indexing_and_reset_per_file(self):
        self.assertEqual(fixture("1/2/26, 01:02 - B: hi")["records"],
                         [{"seq": 1, "kind": "message", "actor": "person-1",
                           "line_count": 1}])

    def test_cli_output_matches_fixture(self):
        source = HERE / "synthetic-chat.txt"
        run = subprocess.run([sys.executable, str(HERE / "chat_fixture.py"), str(source)],
                             capture_output=True, text=True, check=True)
        self.assertEqual(json.loads(run.stdout), fixture(source.read_text()))

    def test_cli_failure_keeps_paths_and_input_out_of_logs(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "sensitive-customer-name.txt"
            source.write_bytes(b"not a chat and invalid utf-8: \xff")
            run = subprocess.run([sys.executable, str(HERE / "chat_fixture.py"), str(source)],
                                 capture_output=True, text=True)
            self.assertEqual(run.returncode, 2)
            self.assertEqual(run.stdout, "")
            self.assertNotIn("sensitive-customer-name", run.stderr)


if __name__ == "__main__":
    unittest.main()
