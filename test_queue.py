from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

class QueueTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.db = Path(tmp.name) / "test.db"

    def run_cli(self, *args, code=0):
        outcome = subprocess.run(
            [sys.executable, str(Path(__file__).with_name("queue_cli.py")),
             "--db", str(self.db), *args], capture_output=True, text=True)
        self.assertEqual(code, outcome.returncode, outcome.stderr)
        return outcome.stdout if code == 0 else outcome.stderr

    def test_priority_and_fifo(self):
        self.run_cli("add", "Demo projector", "--priority", "low")
        self.run_cli("add", "Demo login", "--priority", "urgent")
        self.run_cli("add", "Demo portal", "--priority", "urgent")
        entries = self.run_cli("list").splitlines()
        self.assertEqual(["#2", "#3", "#1"], [line.split()[0] for line in entries])

    def test_status_history(self):
        self.run_cli("add", "Demo issue")
        self.assertIn("in_progress", self.run_cli("advance", "1"))
        self.assertIn("resolved", self.run_cli("advance", "1"))
        self.assertEqual("", self.run_cli("list"))
        self.assertEqual(["open", "in_progress", "resolved"],
            [x.split()[-1] for x in self.run_cli("history", "1").splitlines()])
        self.assertIn("already resolved", self.run_cli("advance", "1", code=1))

    def test_validation(self):
        self.assertIn("printable title", self.run_cli("add", " ", code=1))
        self.assertIn("not found", self.run_cli("history", "99", code=1))
        self.assertIn("invalid choice", self.run_cli("add", "Demo", "--priority", "maybe", code=2))
        self.assertEqual("", self.run_cli("list"))

if __name__ == "__main__":
    unittest.main()
