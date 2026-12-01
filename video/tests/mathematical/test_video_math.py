"""Mathematical verification tests for every equation and numerical example shown in the RST videos."""

from __future__ import annotations

import math
import sys
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO_ROOT / "scripts"))

import numpy as np  # noqa: E402
import run_simulations as sim  # noqa: E402


class TestVideoMathematicalAccuracy(unittest.TestCase):
    def test_role_matrix_4x5_examples(self) -> None:
        raw_m = np.array([
            [8.5, 3.0, 2.0, 3.5, 1.0],
            [2.5, 9.0, 1.5, 2.0, 1.5],
            [1.5, 2.0, 8.8, 1.8, 2.0],
            [1.5, 1.8, 1.2, 8.2, 4.5],
        ])
        col_sums = raw_m.sum(axis=0)
        np.testing.assert_allclose(col_sums, [14.0, 15.8, 13.5, 15.5, 9.0], atol=1e-12)

        m_norm = sim.normalize_role_matrix_cols(raw_m)
        self.assertListEqual([int(np.argmax(m_norm[:, j])) + 1 for j in range(5)], [1, 2, 3, 4, 4])

        alpha_vis = np.array([0.55, 0.15, 0.10, 0.15, 0.05])
        alpha_sup = np.array([0.10, 0.50, 0.30, 0.05, 0.05])
        g_vis = m_norm @ alpha_vis
        g_sup = m_norm @ alpha_sup

        np.testing.assert_allclose(np.round(g_vis, 4), [0.4167, 0.2225, 0.1716, 0.1893], atol=1e-4)
        np.testing.assert_allclose(np.round(g_sup, 4), [0.2169, 0.3508, 0.2865, 0.1458], atol=1e-4)
        self.assertEqual(int(np.argmax(g_vis)) + 1, 1)
        self.assertEqual(int(np.argmax(g_sup)) + 1, 2)

    def test_w99_vs_shared_max_ranks(self) -> None:
        w99 = np.array([0.99, 0.01])
        self.assertTrue(np.all(w99 > 0.0) and np.all(w99 < 1.0))
        self.assertListEqual(sim.ordinal_ranks_desc(w99).tolist(), [1, 2])

        w_shared = np.array([0.45, 0.45, 0.10])
        self.assertListEqual(sim.ordinal_ranks_desc(w_shared).tolist(), [1, 1, 3])

    def test_exact_2x2_robertson_schrodinger_witness(self) -> None:
        d_r = np.diag([1.0, 2.0]).astype(complex)
        d_l = np.diag([-1.0, 1.0]).astype(complex)
        u2 = (1.0 / 5.0) * np.array([[3.0, 4.0j], [4.0j, 3.0]], dtype=complex)
        np.testing.assert_allclose(u2.conj().T @ u2, np.eye(2), atol=1e-12)

        l2 = u2.conj().T @ d_l @ u2
        expected_l2 = (1.0 / 25.0) * np.array([[7.0, -24.0j], [24.0j, -7.0]], dtype=complex)
        np.testing.assert_allclose(l2, expected_l2, atol=1e-12)

        psi2 = np.array([3.0 / 5.0, 4.0 / 5.0], dtype=complex)
        m = sim.uncertainty_metrics(d_r, l2, psi2)
        self.assertAlmostEqual(m["delta_R"], 0.48, places=12)
        self.assertAlmostEqual(m["robertson_bound"], 288.0 / 625.0, places=12)
        self.assertAlmostEqual(m["cov_term"], 2016.0 / 15625.0, places=12)
        self.assertAlmostEqual(m["product"], m["schrodinger_bound"], places=12)
        self.assertAlmostEqual(m["schrodinger_bound"], 0.4785225, places=6)
        self.assertGreater(m["schrodinger_bound"], m["robertson_bound"])

    def test_poke_exit_renormalization(self) -> None:
        w = np.array([0.40, 0.35, 0.25])
        w_after = sim.remove_partner_weights(w, 1)
        np.testing.assert_allclose(w_after, [0.40 / 0.65, 0.0, 0.25 / 0.65], atol=1e-12)
        self.assertAlmostEqual(float(np.sum(w_after)), 1.0, places=12)

    def test_cascade_and_optionality_constants(self) -> None:
        q_ref = 1.0 / (7.0 * 0.72)
        self.assertAlmostEqual(q_ref, 0.1984126984, places=6)

        p = 0.45
        n = 5
        p_sup = 1.0 - (1.0 - p) ** n - n * p * (1.0 - p) ** (n - 1)
        self.assertAlmostEqual(p_sup, 0.743782, places=5)
        p_sup_next = 1.0 - (1.0 - p) ** (n + 1) - (n + 1) * p * (1.0 - p) ** n
        self.assertAlmostEqual(p_sup_next - p_sup, n * (p ** 2) * (1.0 - p) ** (n - 1), places=12)


if __name__ == "__main__":
    unittest.main()

