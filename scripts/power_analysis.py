"""Monte Carlo power analysis for pre-registered hypotheses H1-H4 (numpy only).

Effect sizes below are ASSUMPTIONS (no pilot data exist), chosen to bracket plausible
values; the output is a design aid, not evidence. Seed ledger: SEED_POWER = 202606.
Run: python scripts/power_analysis.py  -> writes paper/data/power_analysis.csv
"""

from __future__ import annotations

import csv
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "paper" / "data" / "power_analysis.csv"
SEED_POWER = 202606
Z_CRIT = {0.05: 1.959964, 0.0125: 2.498, 0.01: 2.575829}  # two-sided normal critical values


def logit_wald_z(X: np.ndarray, y: np.ndarray, iters: int = 25) -> np.ndarray:
    """Newton-Raphson logistic regression; returns Wald z for each coefficient."""
    beta = np.zeros(X.shape[1])
    for _ in range(iters):
        p = 1.0 / (1.0 + np.exp(-np.clip(X @ beta, -30, 30)))
        w = np.clip(p * (1 - p), 1e-9, None)
        H = X.T @ (X * w[:, None]) + 1e-9 * np.eye(X.shape[1])
        step = np.linalg.solve(H, X.T @ (y - p))
        beta += step
        if np.max(np.abs(step)) < 1e-8:
            break
    p = 1.0 / (1.0 + np.exp(-np.clip(X @ beta, -30, 30)))
    w = np.clip(p * (1 - p), 1e-9, None)
    cov = np.linalg.inv(X.T @ (X * w[:, None]) + 1e-9 * np.eye(X.shape[1]))
    return beta / np.sqrt(np.diag(cov))


def power_h1(n: int, a: float, b: float, d: float, alpha: float, reps: int, rng) -> float:
    """Power to detect beta2 (log-option slope) in logit(Y)=b0+d*A+b*logN, with logN = a*A + noise.

    a: A -> logN path (SD units); b: logN -> Y log-odds per SD; d: direct A effect.
    """
    hits = 0
    for _ in range(reps):
        A = rng.standard_normal(n)
        logN = a * A + np.sqrt(1 - a * a) * rng.standard_normal(n)
        eta = -0.8 + d * A + b * logN
        y = (rng.random(n) < 1 / (1 + np.exp(-eta))).astype(float)
        X = np.column_stack([np.ones(n), A, logN])
        hits += abs(logit_wald_z(X, y)[2]) > Z_CRIT[alpha]
    return hits / reps


def jsd(p: np.ndarray, q: np.ndarray) -> float:
    m = 0.5 * (p + q)
    def kl(x, y):
        s = x > 0
        return float(np.sum(x[s] * np.log(x[s] / y[s])))
    return 0.5 * kl(p, m) + 0.5 * kl(q, m)


def power_h2(n_per_arm: int, shift: float, alpha: float, reps: int, perms: int, rng) -> float:
    """Power of a permutation JSD test on 3x3 joint (rank x role) tables between two arms.

    shift: total-variation distance between arm distributions (mass moved off the diagonal).
    """
    base = np.full(9, 1 / 9)
    alt = base.copy()
    alt[:3] += shift / 3  # move `shift` mass from cells 3..8 into cells 0..2
    alt[3:] -= shift / 6
    hits = 0
    for _ in range(reps):
        a = rng.choice(9, size=n_per_arm, p=base)
        b = rng.choice(9, size=n_per_arm, p=alt)
        obs = jsd(np.bincount(a, minlength=9) / n_per_arm, np.bincount(b, minlength=9) / n_per_arm)
        pooled = np.concatenate([a, b])
        ge = 0
        for _ in range(perms):
            rng.shuffle(pooled)
            s = jsd(np.bincount(pooled[:n_per_arm], minlength=9) / n_per_arm,
                    np.bincount(pooled[n_per_arm:], minlength=9) / n_per_arm)
            ge += s >= obs
        hits += (ge + 1) / (perms + 1) < alpha
    return hits / reps


def power_h3(n_subj: int, p_poke: float, base_multi: float, or_per_sd: float, alpha: float,
             reps: int, rng) -> tuple[float, float]:
    """Power for the density slope among poke events; also returns mean multi-exit outcomes (y=1) observed."""
    hits, ev = 0, 0.0
    b = np.log(or_per_sd)
    b0 = np.log(base_multi / (1 - base_multi))
    for _ in range(reps):
        k = rng.binomial(n_subj, p_poke)
        if k < 20:
            continue
        q = rng.standard_normal(k)
        y = (rng.random(k) < 1 / (1 + np.exp(-(b0 + b * q)))).astype(float)
        ev += y.sum()
        if y.sum() < 3 or y.sum() > k - 3:
            continue
        X = np.column_stack([np.ones(k), q])
        hits += logit_wald_z(X, y)[1] > Z_CRIT[alpha]  # two-sided critical value, positive direction only (conservative)
    return hits / reps, ev / reps


def power_h4(n_msgs_per_regime: int, delta: float, alpha_crit_q: float, reps: int, rng) -> float:
    """Power of chi-square homogeneity (regime x partner, 3x3) at message level (ignores clustering)."""
    base = np.array([0.5, 0.3, 0.2])
    shifts = np.array([[0, 0, 0], [delta, -delta, 0], [-delta, 0, delta]])  # per-regime shift
    def stat(counts):
        exp = counts.sum(1, keepdims=True) * counts.sum(0, keepdims=True) / counts.sum()
        return float(((counts - exp) ** 2 / exp).sum())
    null = np.array([stat(np.array([rng.multinomial(n_msgs_per_regime, base) for _ in range(3)]))
                     for _ in range(2000)])
    crit = np.quantile(null, 1 - alpha_crit_q)
    hits = 0
    for _ in range(reps):
        counts = np.array([rng.multinomial(n_msgs_per_regime, base + s) for s in shifts])
        hits += stat(counts) > crit
    return hits / reps


def main() -> None:
    rng = np.random.default_rng(SEED_POWER)
    rows = []
    # Holm step 1 across 4 tests: alpha = 0.05/4 = 0.0125 (H1 pre-registered at 0.01).
    for n in (300, 400, 600, 1000, 1500):  # 400 recruited, 25% attrition -> 300 retained
        for b in (0.2, 0.35):
            rows.append(("H1", f"N={n}; a=0.5; b={b}; d=0.1", "beta2>0 Wald", 0.01,
                         power_h1(n, 0.5, b, 0.1, 0.01, 400, rng)))
    for shift, npa in ((0.10, 150), (0.15, 150), (0.20, 150), (0.15, 300), (0.15, 500), (0.15, 800),
                       (0.10, 800), (0.10, 1500)):
        rows.append(("H2", f"n/arm={npa}; TV={shift}", "permutation JSD", 0.01,
                     power_h2(npa, shift, 0.01, 200, 300, rng)))
    for n_subj in (400, 1000, 2000):
        for orr in (1.5, 2.0):
            pw, ev = power_h3(n_subj, 0.35, 0.25, orr, 0.0125, 400, rng)
            rows.append(("H3", f"N={n_subj}; P(poke)=.35; base=.25; OR/SD={orr}; multi-exit outcomes~{ev:.0f}",
                         "logit slope q (two-sided alpha, positive direction)", 0.0125, pw))
    for n in (200, 500, 1000):
        for delta in (0.05, 0.10):
            rows.append(("H4", f"msgs/regime={n}; shift={delta}", "chi2 homogeneity (message-level)",
                         0.0125, power_h4(n, delta, 0.0125, 400, rng)))
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["hypothesis", "scenario", "test", "alpha", "power"])
        for r in rows:
            w.writerow([*r[:4], f"{r[4]:.3f}"])
            print(r[0], r[1], f"power={r[4]:.3f}")


if __name__ == "__main__":
    main()
