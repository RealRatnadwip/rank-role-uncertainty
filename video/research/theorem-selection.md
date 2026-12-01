# Theorem & Concept Selection

This document defines which mathematical ideas from Relational Superposition Theory (RST v1.2) appear in each video, why each was selected, and how epistemic guardrails are preserved visually and verbally.

## 1. Core Narrative Thesis

- **Long-Form (~8 minutes, 16:9)**: *"The Mathematics of Not Being Someone's First Choice"*
  - Shows how an intentionally tongue-in-cheek interpersonal question ("So what are we?") motivates serious, clean finite-dimensional mathematics—and equally important, where the math stops and empirical psychology would have to begin.
- **Short-Form (~60 seconds, 9:16)**: *"The (0.99, 0.01) Trap"*
  - Uses the sharpest standalone mathematical correction from the v1.1/v1.2 revision: proving why having multiple active connections with weights below $1$ (`DistributedWeights`) does **not** mean nobody is first, contrasting $(0.99, 0.01)$ against genuine tied/context-dependent indeterminacy, and inviting viewers into the full 8-minute breakdown of non-commuting rank and role operators.

## 2. Selected Mathematical Pillars (Long-Form)

1. **Multi-Criteria Pareto Incomparability (`prop:order-failure`)**
   - Why: Immediately answers why a 1D list fails when partners dominate disjoint columns.
   - Visual: 4x5 normalized matrix $\tilde{M}$ highlighting disjoint column peaks, followed by two context weight vectors $\boldsymbol{\alpha}_{\mathrm{vis}}$ and $\boldsymbol{\alpha}_{\mathrm{sup}}$ flipping rank #1 from $G_1$ to $G_2$.
2. **Competition Ordinal Rank & Model A vs. Model B (`def:rank`, `ex:w99-counterexample`, `prop:nobody-first`)**
   - Why: Crucial mathematical honesty from the v1.0 → v1.1 audit. Shows why $w_k < 1$ is insufficient for indeterminacy via $\mathbf{w}_{99} = (0.99, 0.01)$, introducing `SharedMaximum` and context-driven rank reversal.
   - Visual: Simplex bar/vector comparison between $\mathbf{w}_{99} = (0.99, 0.01)$ (clear Rank 1) and a tied/balanced state (`SharedMaximum`).
3. **Hilbert-Space Lift & Non-Commuting Rank/Role Operators (`prop:diag-commute`, `eq:rotated-role`, `thm:rank-role-inequality`)**
   - Why: The titular Rank-Role Uncertainty Principle. Must clearly credit Robertson (1929) and Schrödinger (1930) as established mathematics, explain commutators geometrically via query ordering ($R \to L$ vs. $L \to R$), show $\gamma = 0$ commutes, and verify the exact $2\times 2$ unitary witness $U_2 = \frac{1}{5}\begin{psmallmatrix}3 & 4i \\ 4i & 3\end{psmallmatrix}$.
   - Visual: Basis rotation $U(\gamma)$, visual matrix multiplication $RL - LR \neq 0$, dispersion ellipses/bars vs. Schrödinger bound $B_S$ and Robertson floor $\kappa_R$, plus the 3,200-state scatter verification.
4. **The Poke Rule: Projective Collapse vs. Exit Renormalization (`prin:poke-rule`, `prop:renormalization`)**
   - Why: Contrasts two distinct operations often conflated: coordinate projection $P_k|\Psi\rangle / \|P_k|\Psi\rangle\|$ (probabilistic commitment onto one partner) vs. partner exit $w'_i = w_i / (1 - w_k)$ (including the $n = 1$ vacuum edge case).
   - Visual: Branching state diagram from pre-poke superposition $\to$ silence pause $\to$ collapse onto $|G_k\rangle$ OR deletion of $G_k$ with visible rescaling of surviving bars to sum to $1$.
5. **Markov Drift, Finite-Graph Cascades, and Capped Optionality (`prop:stationary`, `thm:percolation-threshold`, `thm:optionality-monotonicity`)**
   - Why: Shows the dynamical ecosystem around a portfolio without overclaiming: weekday/weekend/stress switching sustains rank entropy (`1.45`–`1.95` bits) and decouples attention occupancy from static scores; $n=8$ friend-graph cascades exhibit smooth finite-size crossovers around $q_{\mathrm{ref}} = 0.1984$ (not sharp infinite-tree phase transitions); Binomial $P(K\ge 2)$ increases mathematically with $n$, while real-world attractiveness mediation (`conj:optionality`) remains an untested empirical hypothesis capped by time budgets ($B_{\max}=3$).
6. **Epistemic Boundary & Formal Verification (`sec:verification`, `sec:hypotheses`, `sec:scope`)**
   - Why: Distinguishes the 20-module, zero-`sorry` Lean 4 algebraic proofs from synthetic simulations and uncollected empirical data (`H1`–`H4`).

## 3. Selected Focus (Short-Form)

- **Hook (0–4s)**: "Having more than one person in your life doesn't mean nobody is first."
- **Core Math (4–38s)**: Contrast `w_k < 1` (`DistributedWeights`) with $\mathbf{w} = (0.99, 0.01)$, competition rank $r_i = 1 + \#\{j : w_j > w_i\}$, and `SharedMaximum` / role-matrix specialization where context weights $\boldsymbol{\alpha}$ flip rank #1.
- **Bridge to Uncertainty & CTA (38–60s)**: Tease non-commuting Rank ($\hat{R}$) and Role ($\hat{L}$) operators ($\Delta R \cdot \Delta L \ge \frac{1}{2}|\langle[\hat{R},\hat{L}]\rangle|$) and direct viewers to the full 8-minute breakdown.
