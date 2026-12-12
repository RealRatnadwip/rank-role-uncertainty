# Theory sources, physics audit, and relatable examples

Added 2026-12-12. Paper text edits are additive; thesis and claims unchanged.
Evidence tags follow `source-map.md`: Established Math / RST Formalization / Behavioral Assumption / Empirical Hypothesis.
Every source below was confirmed by web search (title, venue, year). Page numbers for Wang & Busemeyer 2013 and the Stanley et al. chapter were left out because they were not confirmed.

## Physics audit (paper/sections 03, 04, 06, 07, 12, scope_conditions)

| Item | Verdict |
|---|---|
| Robertson / Schrödinger inequalities (§4) | Correct for any Hermitian pair. 2x2 witness re-computed numerically: Var, expectation, commutator, covariance, B_S = 0.47852, κ_R = 0.4608 all match. |
| d = 2 saturation of Schrödinger | Correct (orthogonal complement is 1-D). |
| κ_R is a constant | Handled: §12 states it is state- and operator-dependent, not universal. |
| Poke = projective (Lüders) update, exit = classical renormalization | Correct and kept distinct. |
| Complex phases | Honestly scoped in §3 and scope table: algebraic encoding, not measured. |
| Sequential query claim (§6.4) | **Overstated, fixed.** "differ whenever commutator ≠ 0" is not true for every state; the formula is a joint probability, not a conditional. Reworded. |
| Entropy proposition (§6.3) | Phrase "unitary-free rank-1 projective measurement" was unclear; reworded to outcome-conditioned state. Math unchanged. |
| "Decoherence cascade" (§7) | Is percolation, not Zurek decoherence. **Added terminology note.** |
| Pre-existing: `lst:lean-schrodinger`, `lst:lean-shared-max` | `\cref` targets have no `\label` in sections/appendices. Not touched; check they are defined elsewhere before release. |

Build note: no TeX toolchain on this machine (`latexmk` missing), so `make pdf` was not run. Static checks passed: all `\cite` keys exist, all 20 new bib entries are cited, new `\cref` targets exist, remark/example environments balanced.

## Claim → source → relatable example

| RST claim | Tag | Sources | Relatable example | Where added |
|---|---|---|---|---|
| Rank does not exist before inquiry; weights are context-built | Behavioral Assumption | Lichtenstein & Slovic 2006; Tversky, Sattath & Slovic 1988; Huber, Payne & Puto 1982; Eastwick & Finkel 2008 | Ranking friends on Sunday vs. when your car breaks down vs. at a wedding | §2 Remark `rem:constructed-preference` |
| Partners hold separable roles | Behavioral Assumption | Sternberg 1986; Foa & Foa 1974; Baxter & Montgomery 1996 | Crisis call vs. travel partner vs. career adviser | §3 paragraph after phases |
| Non-commuting judgments, Hilbert-space probability | RST Formalization | Busemeyer & Bruza 2012; Pothos & Busemeyer 2013; Wang & Busemeyer 2013; Wang et al. 2014 (QQ equality, 70 surveys); Bohr 1928 | Complementarity: two descriptions, one arrangement | §4 Remark `rem:quantum-cognition` |
| Query order matters (poke order) | Empirical Hypothesis (H2) | Moore 2002 (Gallup honesty questions); Wang et al. 2014 | "Enjoy time with me?" then "Exclusive?" vs. reverse | §6 Example `ex:question-order` |
| "Decoherence" cascade | Analogy | Zurek 2003 | Mutual friend reveals you are one of several | §7 terminology note |
| No single "first" can exist | Philosophical framing | Raz 1986; Nagel 1979; Chang 2002 | "We're not putting a label on it" | §13 new subsection |
| Evasiveness is structure, not dishonesty | Empirical Hypothesis | Knobloch & Solomon 1999; Eisenberg 1984; Stanley, Rhoades & Fincham 2011 | Same | §13 new subsection |

## Limits to state honestly

- Quantum cognition shows non-commuting *judgment* structure in surveys; it does not validate RST's operators or any κ value.
- Moore (2002) is cited qualitatively (answers depended on order). Secondary sources report conflicting percentages, so no numbers were quoted.
- Eastwick & Finkel is a speed-dating result about stated ideals, not about concurrent partners.
- Parity / incommensurability are compatible with RST but RST does not depend on them.
- Quantum cognition has critics (see commentaries attached to Pothos & Busemeyer 2013 in BBS); consider adding one explicit critique cite if a reviewer asks.
