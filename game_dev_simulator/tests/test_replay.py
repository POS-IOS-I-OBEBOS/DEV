import copy
import csv
import json
import random
import subprocess
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from game_dev_simulator.core import GameSimulation
from game_dev_simulator.experiment import compare
from game_dev_simulator.main import build_default_simulation
from game_dev_simulator.save import load_game, save_game


class ReplayTests(unittest.TestCase):
    def test_isolated_random_streams(self):
        before = random.getstate()
        first, second = (build_default_simulation(42) for _ in range(2))
        for _ in range(52):
            first.run_step()
            second.run_step()
        self.assertEqual(first.to_dict(), second.to_dict())
        self.assertEqual(first.studio.cash, 287977)
        self.assertEqual(before, random.getstate())

    def test_replay_after_json_checkpoint(self):
        original = build_default_simulation(7)
        for _ in range(15):
            original.run_step()
        restored = GameSimulation.from_dict(json.loads(json.dumps(original.to_dict())))
        for _ in range(65):
            original.run_step()
            restored.run_step()
            self.assertEqual(original.to_dict(), restored.to_dict())

    def test_legacy_save(self):
        data = build_default_simulation().to_dict()
        del data["rng_state"]
        restored = GameSimulation.from_dict(data)
        restored.run_step()
        self.assertEqual(restored.current_week, 2)

    def test_identical_employees_are_distinct(self):
        sim = build_default_simulation(3)
        twin = copy.copy(sim.studio.employees[0])
        sim.studio.employees.append(twin)
        sim.studio.projects[0].assigned_employees = [twin]
        studio = GameSimulation.from_dict(sim.to_dict()).studio
        self.assertIs(studio.projects[0].assigned_employees[0], studio.employees[-1])
        self.assertNotEqual(studio.employees[0], studio.employees[-1])

    def test_failed_write_preserves_old_save(self):
        with TemporaryDirectory() as folder:
            target = Path(folder) / "game.json"
            sim = build_default_simulation(2)
            save_game(sim, target)
            sim.run_step()
            with patch("json.dump", side_effect=OSError("disk full")):
                with self.assertRaises(OSError):
                    save_game(sim, target)
            self.assertEqual(load_game(target).current_week, 1)
            self.assertEqual(list(target.parent.iterdir()), [target])

    def test_paired_runs(self):
        rows = list(compare(2, 1, 10))
        self.assertEqual([(r.seed, r.assigned) for r in rows], [(10, 2), (10, 3), (11, 2), (11, 3)])
        self.assertTrue(all(r.release_week is None for r in rows))
        self.assertEqual(rows, list(compare(2, 1, 10)))

    def test_invalid_runs(self):
        with self.assertRaises(ValueError):
            list(compare(0))

    def test_export_formats(self):
        cmd = [sys.executable, "-S", "-m", "game_dev_simulator.experiment", "--runs", "2"]
        result = subprocess.check_output(cmd, text=True)
        rows = list(csv.DictReader(result.splitlines()))
        data = json.loads(subprocess.check_output(cmd + ["--format", "json"]))
        self.assertEqual(len(data), 4)
        self.assertEqual([int(row["end_cash"]) for row in rows], [r["end_cash"] for r in data])
