import copy
import json
import subprocess
import sys
import unittest
from pathlib import Path
from stress import analyze


def panel(groups):
    return {"models": ["A", "B"], "instances": [
        {"id": str(i), "group": group, "outcomes": {"A": a, "B": b}}
        for i, (group, a, b) in enumerate(groups)
    ]}


class StressTests(unittest.TestCase):
    def test_ties_are_not_flips_and_minimum_is_two(self):
        data = panel([("one", True, False), ("two", True, False), ("three", False, True)])
        for m in analyze(data)["methods"].values():
            self.assertEqual(m["minimum_unique_flip_deletions"], 2)
            self.assertEqual(m["deletion_levels"][1]["counts"]["tie"], 2)
            self.assertEqual(m["deletion_levels"][1]["counts"]["unique_flip"], 0)
            self.assertEqual(m["deletion_levels"][2]["counts"]["unique_flip"], 1)
            self.assertEqual(m["deletion_levels"][2]["witnesses"]["unique_flip"],
                             {"removed": ["one", "two"], "leaders": ["B"]})

    def test_task_and_group_weighting_can_reverse_order(self):
        data = panel([("big", True, False)] * 5 + [("small", False, True), ("tiny", False, True)])
        out = analyze(data, 0)["methods"]
        self.assertEqual(out["task_weighted"]["baseline"]["leaders"], ["A"])
        self.assertEqual(out["equal_group"]["baseline"]["leaders"], ["B"])
        self.assertEqual(out["equal_group"]["baseline"]["scores"]["B"]["score"], "2/3")

    def test_baseline_tie_and_empty_remainder(self):
        data = panel([("one", True, False), ("two", False, True)])
        for m in analyze(data)["methods"].values():
            self.assertFalse(m["unique_flip_defined"])
            self.assertIsNone(m["deletion_levels"][1]["counts"]["unique_flip"])
            self.assertEqual(m["deletion_levels"][1]["counts"]["unique_after_baseline_tie"], 2)
            self.assertEqual(m["deletion_levels"][2]["status"], "unable_to_test_empty_remainder")

    def test_missing_or_nonboolean_outcome_is_not_imputed(self):
        full = panel([("one", True, False)])
        for values in ({"A": True}, {"A": True, "B": 0}, {"A": True, "B": None}):
            data = copy.deepcopy(full)
            data["instances"][0]["outcomes"] = values
            r = subprocess.run([sys.executable, str(Path(__file__).with_name("stress.py")), "-"],
                               input=json.dumps(data), capture_output=True, text=True)
            self.assertEqual(r.returncode, 2)
            self.assertEqual(json.loads(r.stdout)["status"], "unable_to_test")

    def test_cli_valid_panel(self):
        p = panel([("one", True, False), ("two", True, False), ("three", False, True)])
        r = subprocess.run([sys.executable, str(Path(__file__).with_name("stress.py")), "-",
                            "--max-delete", "1"], input=json.dumps(p), capture_output=True, text=True)
        self.assertEqual(r.returncode, 0)
        self.assertIsNone(json.loads(r.stdout)["methods"]["equal_group"]["minimum_unique_flip_deletions"])


if __name__ == "__main__":
    unittest.main()
