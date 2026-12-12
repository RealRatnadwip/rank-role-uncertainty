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

## Hypotheses H1-H4: literature status and power (round 2)

No data exist, so nothing is confirmed. Added to `paper/sections/hypotheses.tex`: per-H prior evidence, preliminary assessment, power/analysis plan, a status table (`tab:hyp-status`) and a power table (`tab:power`). Power script: `scripts/power_analysis.py` (seed 202606, numpy only) writes `paper/data/power_analysis.csv`; sanity tests in `tests/test_power_analysis.py`.

| H | Closest evidence | Status | Main finding |
|---|---|---|---|
| H1 option mediation | Bruch & Newman 2018; Hitsch et al. 2010; Finkel et al. 2012 | Plausible, untested | Incoming interest concentrates on desirable users, but selectivity is a rival. Stated N>=400 gives ~16% power for beta2=0.2; ~1500 retained needed for ~70%. |
| H2 order effect | Tourangeau & Rasinski 1988; Moore 2002; Wang & Busemeyer 2013; Wang et al. 2014 | Supported by analogy | 150/arm detects only large shifts (TV 0.2 ~36%); ~500/arm gives ~87% at TV 0.15. QQ equality added as secondary criterion. |
| H3 network exit | Felmlee 2001; McDermott, Fowler & Christakis 2013; Granovetter; Watts | Plausible, untested | Event-limited: N=400 gives ~36 poke events, ~29% power at OR 1.5/SD; N=1000 ~76%. |
| H4 regime drift | Golder & Macy 2011; Saramaki et al. 2014 | Rhythm documented | Message-level chi2 is optimistic (ignores clustering); partner availability is the dominant confound. |

Caveats: effect sizes in the power script are assumptions; the cited papers were confirmed by search for title/venue/year, and the "prior evidence" sentences paraphrase their abstracts, not full texts. Pre-registration (OSF) is a to-do, not done.
Test note: `tests/test_rst_invariants.py` fails to import here because `scipy` is not installed (pre-existing, unrelated).

## Round 3: claim-level verification ledger (checked 2026-12-12)

Method: each cited work's abstract (or open full text) fetched and compared to the sentence it supports. Paper-side ledger: `paper/sections/app_f_evidence.tex`.

**Corrections made because a source did not say what I had attached to it**
- `hitsch2010click` (QME): abstract reports similarity preferences, same-race preferences, gender differences. It does NOT show "agreement on who is desirable" (that was my earlier wording). Reassigned to a rival role (desirability is not purely vertical). Hierarchy claim now rests on `bruch2018aspirational` only.
- `eastwick2008mate`: finding is that ideals failed to predict desire at the event. Round-1 wording was right, but one-sided; `eastwick2025worldwide` (N=10,358, 43 countries) found significant but modest matching (beta .19 / .11 pattern metric; ~.04 trait-level). Text now says "weak, not null".
- `stanley2011ambiguity`: chapter *posits* increasing/motivated ambiguity; wording changed from "described" to "argued ... posit rather than test".
- `saramaki2014signatures`: shows *persistence* of the rank-ordered call signature (students, 18 months). That cuts against H4; text now says so.
- `golder2011mood`: mood in Twitter data, not contact share; wording narrowed.
- Boyer-Kassem et al. 2016: dropped (only title confirmed, claim not verified). The classic-probability rival is Kellen, Singmann & Batchelder 2018 (my earlier "Boyer-Kassem" attribution for that title was wrong).

**Added counter-evidence**: `kellen2018classic` (classical repeat-choice models yield QQ equality), `khrennikov2014problem` (Hermitian models: order effects vs response replicability conflict — relevant to poke-as-projector).
**Added**: `joel2017desire`, `haupert2017cnm`, DOIs on 19 entries, pages for `wang2013qq`.

**Not verified / left as is**: Busemeyer & Bruza 2012 (book; framework only); Raz/Nagel/Chang positions checked only via SEP and publisher snippets; McDermott et al. abstract read only in part ("divorce can spread between..."); Sternberg/Foa/Baxter from snippets. No full-text read of paywalled items.

## Fact-check pass (2026-12-12): every added claim re-checked against source text

**Corrected in this pass**
- Tversky, Sattath & Slovic 1988: abstract is about choice vs *matching* (plus preference reversal); my text said "choice and pricing". Fixed.
- Huber, Payne & Puto 1982: effect is that an asymmetrically dominated option raises the share of the option that dominates it; my text said it "changes which of two others is chosen". Fixed.
- Wang et al. 2014: "strongly supported in 70 national surveys and two laboratory experiments"; my text said "held across". Fixed (paper §4, H2).
- Knobloch & Solomon 1999: self and partner uncertainty were empirically distinct, but relationship items cross-loaded on both; my text said three distinct sources. Fixed.
- Foa & Foa: removed my embellishment "that different people supply differently" (only "six resource classes" is verified).
- Baxter & Montgomery: now "ongoing contradictory needs, for example autonomy and connection" (not "coexist rather than resolve").
- Eisenberg 1984: now "promotes unified diversity in organizations" (the abstract's wording).
- Nagel 1979: narrowed to "ethics may be unable to supply a decision procedure for conflicts between values"; "irreducibly plural" was not verified.
- Felmlee 2001 = 290 student dating couples; McDermott et al. = marriages. H3 text now says so, not "committed marriages" for both.
- H3 power text: N=400 gives ~140 pokes (0.35*400), of which ~36 are multi-partner exits. Text and script label said "36 poke events"; that was wrong.
- H3 power test labeled "one-sided" but used a two-sided critical value; relabeled "two-sided alpha, positive direction" (conservative). Numbers unchanged.
- §6 relatable example: "tends to feel different" asserted an unmeasured fact; now "may be answered differently ... an illustration, not a measured result".

**Confirmed correct**: Wang & Busemeyer 2013 pp. 689-710; Wang et al. 2014 111(26):9431-9436; Pothos & Busemeyer BBS 36(3):255-274; Moore 2002 66(1):80-91 (Clinton-first: Clinton 50%, Gore 68%); Saramaki et al. PNAS 111:942-947; Chang Ethics 112(4):659-688; Kellen et al. Decision 5(4):323-338 (comparable fit to the quantum model); Khrennikov et al. PLoS ONE 9(10):e110909 (Hermitian models: replicability only in a way incompatible with order effects); Eastwick 2025 betas (.19, .11, .04); Haupert 21.9%/21.2%; Bruch & Newman (hierarchy consistent across 4 cities; ~25% more desirable pursuit); Zurek, Sternberg, Joel 2017, Eastwick & Finkel 2008 abstracts.
**Numbers**: all power figures quoted in hypotheses.tex re-matched to `paper/data/power_analysis.csv`; z critical values checked (2.498 -> two-sided p = .0125); 2x2 uncertainty witness recomputed numerically in round 1 (all values match).
**Still not verified from full text**: Busemeyer & Bruza 2012, Raz 1986, Nagel 1979, Foa & Foa 1974, Baxter & Montgomery 1996 (books; positions checked via abstracts, reviews, SEP), McDermott abstract only partly read.
