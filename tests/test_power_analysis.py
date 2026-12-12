"""Sanity checks for scripts/power_analysis.py (power must rise with N; null must hold size)."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import power_analysis as pa  # noqa: E402


class TestPower(unittest.TestCase):
    def test_h1_power_increases_with_n(self) -> None:
        rng = np.random.default_rng(1)
        lo = pa.power_h1(150, 0.5, 0.35, 0.1, 0.01, 150, rng)
        hi = pa.power_h1(800, 0.5, 0.35, 0.1, 0.01, 150, rng)
        self.assertGreater(hi, lo)

    def test_h1_null_size_controlled(self) -> None:
        rng = np.random.default_rng(2)
        self.assertLess(pa.power_h1(400, 0.5, 0.0, 0.1, 0.01, 300, rng), 0.05)

    def test_h4_null_size_controlled(self) -> None:
        rng = np.random.default_rng(3)
        self.assertLess(pa.power_h4(300, 0.0, 0.0125, 300, rng), 0.05)


if __name__ == "__main__":
    unittest.main()
