"""Run without site-packages, even on machines with Pygame installed."""
import json
import subprocess
import sys
import unittest
from pathlib import Path


def invoke(*args, stdin=""):
    return subprocess.run(
        [sys.executable, "-S", "-X", "utf8", "-m", "game_dev_simulator.main", *args],
        input=stdin, capture_output=True, encoding="utf-8", timeout=15,
        cwd=Path(__file__).resolve().parents[2],
    )


class EntryPointTests(unittest.TestCase):
    def test_text_mode(self):
        result = invoke(stdin="1\n0\n")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Неделя завершена", result.stdout)

    def test_seeded_report(self):
        args = ("--weeks", "12", "--seed", "42")
        result = invoke(*args)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout)["week"], 13)
        self.assertEqual(result.stdout, invoke(*args).stdout)

    def test_invalid_options(self):
        for args in [("--weeks", "0"), ("--gui", "--weeks", "1")]:
            self.assertEqual(invoke(*args).returncode, 2)

    def test_gui_install_hint(self):
        result = invoke("--gui")
        self.assertEqual(result.returncode, 2)
        self.assertIn("pip install pygame", result.stderr)
