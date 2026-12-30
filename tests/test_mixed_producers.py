"""Regressions for mixed producers."""

import json
import unittest
from pathlib import Path

from handoffrefforge import analyze

ROOT = Path(__file__).resolve().parents[1] / "examples"


def example(name="mixed_producers"):
    return json.loads((ROOT / (name + ".json")).read_text(encoding="utf-8"))


class MixedProducersTests(unittest.TestCase):
    def test_published_report_and_input_stability(self):
        data = example()
        self.assertEqual(analyze(data, ROOT), example("mixed_producers.report"))
        self.assertEqual(data, example())

    def test_individually_valid_artifacts_can_be_mixed(self):
        report = analyze(example(), ROOT)
        self.assertEqual(report["summary"]["resolved"], 2)
        self.assertFalse(report["ok"])
        data = example()
        data["artifacts"][1]["run"] = "train-1"
        self.assertTrue(analyze(data, ROOT)["ok"])

    def test_pin_explains_expected_and_actual_owner(self):
        data = example()
        data["required"][1]["producer"] = "train-1"
        errors = analyze(data, ROOT)["details"]["violations"]
        self.assertEqual(len(errors), 1)
        self.assertEqual(errors[0]["reason"], "producer_mismatch")
        self.assertEqual(errors[0]["actual_run"], "train-2")

    def test_incomplete_run_has_precedence(self):
        data = example()
        data["runs"][1]["status"] = "running"
        self.assertEqual(
            [e["reason"] for e in analyze(data, ROOT)["details"]["violations"]],
            ["producer_not_complete"],
        )

    def test_invalid_groups(self):
        for groups in [
            None,
            [["scores"]],
            [["weights", "weights"]],
            [["unknown", "weights"]],
            [["weights", "scores"], ["scores", "weights"]],
        ]:
            with self.assertRaises(ValueError):
                analyze(dict(example(), same_run=groups), ROOT)
