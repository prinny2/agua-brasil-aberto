"""Standalone unit tests for models/horner.py (no private pipeline dependencies)."""

from __future__ import annotations

import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import horner as H  # noqa: E402


class TestHornerStandalone(unittest.TestCase):
    def test_num_parsing(self) -> None:
        self.assertAlmostEqual(H.num("1.067,0"), 1067.0)
        self.assertAlmostEqual(H.num("242,0"), 242.0)
        self.assertAlmostEqual(H.num("2581+3"), 2581.3)

    def test_horner_multi_valid_warming(self) -> None:
        readings = [
            {"t_c": 70.0, "tc_h": 1.0, "dt_h": 4.0},
            {"t_c": 71.0, "tc_h": 1.0, "dt_h": 6.0},
            {"t_c": 74.9, "tc_h": 1.0, "dt_h": 24.0},
        ]
        res = H.horner_multi(readings)
        self.assertTrue(res["ok"], res)
        self.assertGreater(res["t_c"], 74.9)

    def test_horner_multi_rejects_flat_copy_trap(self) -> None:
        readings = [
            {"t_c": 70.0, "tc_h": 1.0, "dt_h": 4.0},
            {"t_c": 70.0, "tc_h": 1.0, "dt_h": 12.0},
        ]
        res = H.horner_multi(readings)
        self.assertFalse(res["ok"])
        self.assertEqual(res["motivo"], "armadilha_agp")

    def test_horner_multi_rejects_inverted_cooling(self) -> None:
        readings = [
            {"t_c": 75.0, "tc_h": 1.0, "dt_h": 4.0},
            {"t_c": 70.0, "tc_h": 1.0, "dt_h": 12.0},
        ]
        res = H.horner_multi(readings)
        self.assertFalse(res["ok"])
        self.assertEqual(res["motivo"], "invertido")

    def test_harrison_1983_range(self) -> None:
        self.assertIsNone(H.harrison_1983(500.0))
        dt = H.harrison_1983(2000.0)
        self.assertIsNotNone(dt)
        self.assertGreater(dt, 0.0)


if __name__ == "__main__":
    unittest.main()
