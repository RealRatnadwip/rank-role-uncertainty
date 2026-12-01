# Mathematical Validation Ledger

All numerical values, matrices, and equations displayed on screen in both videos have been cross-checked against `paper/sections/*.tex`, `lean/RST/**/*.lean`, `scripts/run_simulations.py`, and `paper/data/summary.json`.

## 1. Benchmark $4 \times 5$ Role Matrix (`ex:role-aggregation`, Seed `202605`)

Raw matrix $M_{4 \times 5}$ (rows $G_1\dots G_4$, columns $r_1\dots r_5$):
$$
M_{4\times 5} =
\begin{pmatrix}
8.5 & 3.0 & 2.0 & 3.5 & 1.0 \\
2.5 & 9.0 & 1.5 & 2.0 & 1.5 \\
1.5 & 2.0 & 8.8 & 1.8 & 2.0 \\
1.5 & 1.8 & 1.2 & 8.2 & 4.5
\end{pmatrix}
$$
- Column sums: $(14.0, 15.8, 13.5, 15.5, 9.0)$ (all strictly positive; zero-column guard sets $\tilde{M}_{ij}=0$ when $S_j=0$).
- Disjoint column leaders: $G_1$ leads $r_1$ ($8.5/14.0 = 0.6071$), $G_2$ leads $r_2$ ($9.0/15.8 = 0.5696$), $G_3$ leads $r_3$ ($8.8/13.5 = 0.6519$), $G_4$ leads $r_4$ ($8.2/15.5 = 0.5290$) and $r_5$ ($4.5/9.0 = 0.5000$).
- Visibility weights $\boldsymbol{\alpha}_{\mathrm{vis}} = (0.55, 0.15, 0.10, 0.15, 0.05)$:
  $G(\boldsymbol{\alpha}_{\mathrm{vis}}) = (0.4167, 0.2225, 0.1716, 0.1893)$ $\implies$ **$G_1$ is Rank 1**.
- Support weights $\boldsymbol{\alpha}_{\mathrm{sup}} = (0.10, 0.50, 0.30, 0.05, 0.05)$:
  $G(\boldsymbol{\alpha}_{\mathrm{sup}}) = (0.2169, 0.3508, 0.2865, 0.1458)$ $\implies$ **$G_2$ is Rank 1**.
- Across 1,000 $\mathrm{Dirichlet}(1,1,1,1,1)$ weightings: top-1 counts are `(227, 190, 253, 330)` (`22.7%`, `19.0%`, `25.3%`, `33.0%`).

## 2. Competition Rank & `w99` Counterexample (`ex:w99-counterexample`, `prop:nobody-first`)

- Competition ordinal rank: $r_i(\mathbf{w}) = 1 + \#\{j \in \{1,\dots,n\} : w_j > w_i\}$.
- $\mathbf{w}_{99} = (0.99, 0.01)$: satisfies `DistributedWeights` ($\exists i \neq j, w_i > 0 \land w_j > 0$) and $\forall k, w_k < 1$, yet $r_1(\mathbf{w}_{99}) = 1$ and $r_2(\mathbf{w}_{99}) = 2$ (`UniqueMaximum`).
- `SharedMaximum`: $\exists i \neq j$ both attaining $\max_k w_k \implies$ no `UniqueMaximum`, and $r_i = r_j = 1$.

## 3. Exact $2 \times 2$ Unitary Witness (`ex:uncertainty-2x2`, `Robertson.lean`)

- $D_{R,2} = \mathrm{diag}(1, 2)$, $D_{L,2} = \mathrm{diag}(-1, 1)$.
- Unitary context rotation: $U_2 = \frac{1}{5}\begin{pmatrix} 3 & 4i \\ 4i & 3 \end{pmatrix}$ satisfies $U_2^\dagger U_2 = I_2$ (`U2_unitary`).
- Rotated role observable:
  $$
  \hat{L}_2 = U_2^\dagger D_{L,2} U_2 = \frac{1}{25}\begin{pmatrix} 7 & -24i \\ 24i & -7 \end{pmatrix}, \qquad
  [D_{R,2}, \hat{L}_2] = \frac{1}{25}\begin{pmatrix} 0 & 24i \\ 24i & 0 \end{pmatrix}.
  $$
- State $\ket{\Psi_2} = \frac{1}{5}(3, 4)^\top$ (norm squared $(9+16)/25 = 1$):
  - $\langle D_{R,2} \rangle = 41/25 = 1.64$, $\mathrm{Var}(D_{R,2}) = 144/625 \implies \Delta R = 12/25 = 0.48$.
  - $\langle \hat{L}_2 \rangle = -49/625 = -0.0784$, $\mathrm{Var}(\hat{L}_2) = 388224/390625 \implies \Delta L \approx 0.99692$.
  - $\Delta R \cdot \Delta L = \sqrt{223617024 / 244140625} \approx 0.47852$ (Wait: check exact arithmetic! $\frac{12}{25} \cdot \frac{\sqrt{388224}}{625} = \frac{12 \cdot 623.07624}{15625} \approx 0.4785225$! And $4 \cdot \mathrm{Var}(R)\mathrm{Var}(L) = 4 \cdot \frac{144}{625} \cdot \frac{388224}{390625} = \frac{223617024}{244140625}$, so $\sqrt{\text{RHS}}/2 = \sqrt{55904256/244140625} = 0.4785225$!).
  - $\langle \Psi_2 | [D_{R,2}, \hat{L}_2] | \Psi_2 \rangle = \frac{576}{625}i \implies \kappa_R = \frac{1}{2} \cdot \frac{576}{625} = \frac{288}{625} = 0.46080$.
  - Centered anticommutator: $\mathrm{Re}\langle \Psi_2 | \{\hat{R}', \hat{L}'\} | \Psi_2 \rangle = -\frac{4032}{15625} \implies \mathrm{Cov} = -\frac{2016}{15625} = -0.129024$.
  - Exact Schrödinger equality in $d=2$: $\sqrt{\kappa_R^2 + \mathrm{Cov}^2} = \sqrt{0.46080^2 + (-0.129024)^2} \approx 0.4785225 = \Delta R \cdot \Delta L$.
- Also at $\gamma = 0$: $[D_R, D_L] = 0$, $\kappa_R = 0$ identically.
- Sweep (Seed `202604`, $N = 3{,}200$ states): `0` Robertson violations, `0` Schrödinger violations; across $\gamma > 0$, median $\Delta R \cdot \Delta L = 0.4996$, median $B_S = 0.4409$, median $\kappa_R = 0.1087$.

## 4. Poke Collapse & Exit Renormalization (`ex:renorm-triad`, `prop:renormalization`)

- Projective collapse: $\ket{\Psi} \to P_k\ket{\Psi}/\|P_k\ket{\Psi}\| = \ket{e_k}\otimes\ket{G_k}$ with probability $w_k = |a_k|^2$.
- Exit renormalization (from `ex:renorm-triad`): $\mathbf{w} = (0.40, 0.35, 0.25)$; if $G_2$ exits ($w_2 = 0.35 < 1$), surviving weights become $\mathbf{w}' = (0.40/0.65, 0, 0.25/0.65) \approx (0.6154, 0, 0.3846)$.
- $n=1$ boundary: $w_1 = 1$, $1 - w_1 = 0$, no simplex renormalization exists (empty state).

## 5. Markov Drift, Cascades, and Optionality

- **Markov (Seed `202601`)**: $P_{\mathrm{week}} = (0.85 P^{(\mathrm{wd})} + 0.15 P^{(\mathrm{st})})^5 (0.85 P^{(\mathrm{we})} + 0.15 P^{(\mathrm{st})})^2$ gives stationary $\pi_{\mathrm{week}} = (0.2511, 0.2248, 0.1462, 0.3779)$, contrasting with $12$-state homogeneous marginal $(0.3334, 0.3087, 0.1741, 0.1838)$ and static support score $G_4(\boldsymbol{\alpha}_{\mathrm{sup}}) = 0.1458$. Final 90-day entropy: `1.4501` bits.
- **Cascades (Seed `202603`, $n=8$, $p_{\mathrm{tx}}=0.72$, $\theta=0.60$)**: Infinite-tree reference $q_{\mathrm{ref}} = ((n-1)p_{\mathrm{tx}})^{-1} \approx 0.1984$ ($R_0 = 1$). At $q = 0.20$, finite-size ER cascade probability is `0.2933` (`29.33%`), rising smoothly to `0.9753` (`97.53%`) at $q = 0.60$.
- **Optionality (Seed `202602`, $4{,}000$ trials/point)**: $P_{\mathrm{sup}}(n,p) = 1 - (1-p)^n - np(1-p)^{n-1}$ with exact step $np^2(1-p)^{n-1} \ge 0$. At $n=5, p=0.45$: exact `0.7438`, MC `0.7318`; under $B_{\max}=3$ budget crowding at $n=10$, mean kept is `3.4947` vs. unconstrained `4.5000`. Note clearly: monotonicity in attractiveness $A$ holds *conditionally* on $n(A)$ increasing; empirical mediation (`H1`) is untested.
