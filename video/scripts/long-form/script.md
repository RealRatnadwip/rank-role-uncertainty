# Long-Form Script — *The Mathematics of Not Being Someone's First Choice*

- **Format**: 16:9 Widescreen (`1920 × 1080`, `30 FPS`)
- **Target Duration**: ~8 minutes (`08:00` / `480s`)
- **Title**: *The Mathematics of Not Being Someone's First Choice*
- **End Card**: *The Rank-Role Uncertainty Principle — Relational Superposition Theory*

---

## Scene 01 — Cold Open (`00:00 – 00:38`, ~38s)

**[VISUAL]**: Desaturated archival/editorial late-night phone glow over a quiet table, transitioning to clean minimalist cards representing functional moments: *Saturday dinner*, *2:14 a.m. voice note*, *airport pickup*, *occasional check-in*. Subtle typing indicator pulse (`...`) appears on an abstract message thread and freezes.

**[NARRATION]**:
> Most writing about dating assumes there is a secret list somewhere.
> A first choice, a second choice, and a quiet runner-up waiting in line.
> So when someone refuses to tell you where you stand, the usual explanation is that they're hiding the list.
>
> But look closely at how people actually allocate their time.
> One person gets the weekend dinners. Another gets the two-a.m. voice notes when something goes wrong. A third helps sort out logistics when life gets messy. A fourth gets a check-in every few weeks, just warm enough to keep the thread alive.
>
> Then one day, someone finally asks: *"So what are we?"*
>
> There's always a pause after that question. And maybe the pause isn't dishonesty. Maybe the list never existed at all.

---

## Scene 02 — Why a Single List Breaks (`00:38 – 01:28`, ~50s)

**[VISUAL]**: A crisp 1D vertical ladder (`1, 2, 3, 4`) trying to hold partners $G_1, G_2, G_3, G_4$. Icons for *Visibility*, *Emotional Support*, *Logistics*, *Weekend* pull the ladder apart into a 2D/multi-axis space. Show strict Pareto incomparability (`prop:order-failure`) and the $3\times 3$ Condorcet cycle (`ex:condorcet-cycle`: $G_1 \succ G_2 \succ G_3 \succ G_1$).

**[NARRATION]**:
> Classical matching theory—from Gale and Shapley's 1962 marriage model onward—starts with a total order. Every candidate gets an integer rank: one, two, three, four.
>
> That works fine when you're comparing things along a single dimension.
>
> The trouble starts when partners stop being interchangeable substitutes and start specializing in different jobs. If person one leads on public social visibility, person two leads on emotional support, and person three leads on practical reliability, no pair Pareto-dominates another. You can't flatten three incomparable peaks onto one ladder without throwing information away.
>
> Even pairwise majority voting across weekly contexts fails. If you compare three partners across weekday logistics, Friday debriefs, and Saturday nights, preference can cycle: one beats two, two beats three, and three beats one.
>
> So asking "who is first?" without specifying a context is asking for a number the system hasn't even defined.

---

## Scene 03 — Functional Role Matrices (`01:28 – 02:38`, ~70s)

**[VISUAL]**: Construct the benchmark $4\times 5$ matrix $M_{4\times 5}$ row by row ($G_1\dots G_4$) and column by column ($r_1\dots r_5$). Animate column sums $(14.0, 15.8, 13.5, 15.5, 9.0)$ normalizing into $\tilde{M}$ (with zero-column guard badge). Highlight the diagonal-like column peaks. Then sweep context vector $\boldsymbol{\alpha}$ from $\boldsymbol{\alpha}_{\mathrm{vis}}$ ($G_1 = 0.4167$) to $\boldsymbol{\alpha}_{\mathrm{sup}}$ ($G_2 = 0.3508$), followed by the 1,000-sample Dirichlet simplex bar chart `(22.7%, 19.0%, 25.3%, 33.0%)`.

**[NARRATION]**:
> To study this cleanly, Relational Superposition Theory replaces the one-dimensional list with a non-negative role matrix $M$.
>
> Each row is a partner, $G_1$ through $G_4$. Each column is a distinct relational role: public visibility, late-night emotional support, financial or practical help, weekend leisure, and low-cadence contingency.
>
> Dividing each column by its total activity—with a zero-column guard so an unused role never divides by zero—gives a normalized matrix $\tilde{M}$. Notice the structure: $G_1$ dominates visibility, $G_2$ dominates emotional support, $G_3$ dominates practical help, and $G_4$ leads weekends and reserve check-ins.
>
> Now, suppose you try to force a single ranking anyway by taking a weighted average, $G_i(\boldsymbol{\alpha}) = \sum_j \alpha_j \tilde{M}_{ij}$.
>
> Weight public visibility heavily, and $G_1$ takes rank one at $0.417$. Shift weight to emotional and practical support on a hard week, and $G_2$ jumps to rank one at $0.351$.
>
> Sample a thousand random context weightings across the five roles, and every single partner wins rank one at least nineteen percent of the time. The matrix has no universal winner. Only context-dependent rankings.

---

## Scene 04 — Relational Superposition & The `(0.99, 0.01)` Trap (`02:38 – 03:42`, ~64s)

**[VISUAL]**: Introduce the normalized weight simplex $\mathbf{w} \in \Delta^{n-1}$ and the composite vector $|\Psi\rangle = \sum_i a_i (|e_i\rangle \otimes |G_i\rangle)$ with $w_i = |a_i|^2$. Explicit epistemic callout: *Algebraic lift, not literal quantum physics*. Then show the Model A vs. Model B split: animate $\mathbf{w}_{99} = (0.99, 0.01)$ with competition rank formula $r_i(\mathbf{w}) = 1 + \#\{j : w_j > w_i\}$, contrasting it against `SharedMaximum` $(0.45, 0.45, 0.10)$.

**[NARRATION]**:
> Now here is where the math gets surprisingly sharp—and where an earlier version of this model actually made a mistake.
>
> We can track overall attention with a probability vector $\mathbf{w}$, or lift those weights into unit amplitudes $|\Psi\rangle = \sum_i a_i |e_i\rangle \otimes |G_i\rangle$, where $w_i = |a_i|^2$.
>
> To be clear: human dating isn't literally quantum mechanics. Complex amplitudes here are an algebraic tool for modeling how different conversational contexts rotate your evaluation—without claiming that feelings carry measurable physical phases.
>
> Now, the trap. Early on, it's tempting to say: if at least two partners have positive weights, then every weight $w_k$ is strictly less than one—therefore, nobody is first.
>
> That inference is false. Look at $\mathbf{w} = (0.99, 0.01)$. Both weights are positive. Both are strictly less than one. Yet by competition ordinal rank—one plus the count of partners with strictly higher weight—partner one is undeniably rank one.
>
> Sub-unit weight only rules out monopoly. Genuine rank-one indeterminacy requires either a shared maximum—two or more partners tied at the top—or shifting contexts that keep reversing who leads.

---

## Scene 05 — Rank-Role Uncertainty (`03:42 – 05:25`, ~103s)

**[VISUAL]**: Show the two questions side-by-side: *"Where do I stand?"* ($\hat{R} = \mathrm{diag}(1,\dots,d)$) vs. *"What am I to you?"* ($\hat{L}(\gamma) = U(\gamma)^\dagger D_L U(\gamma)$). First show $\gamma = 0$: diagonal matrices commuting cleanly ($RL - LR = 0$). Then rotate context by $\gamma \neq 0$: animate order difference $R(L|\Psi\rangle)$ vs. $L(R|\Psi\rangle)$. Show archival portraits of H. P. Robertson (1929) and Erwin Schrödinger (1930) as the established theorem card appears. Walk through the exact $2\times 2$ witness $U_2$, $|\Psi_2\rangle = \frac{1}{5}(3,4)^\top$, $\Delta R \cdot \Delta L = B_S \approx 0.47852 > \kappa_R = 0.46080$, and conclude with the 3,200-sample sweep plot showing zero violations.

**[NARRATION]**:
> That context sensitivity brings us to the central construction of the paper: the Rank-Role Uncertainty Principle.
>
> Suppose we represent the question "where do I stand?" as a Hermitian rank operator $\hat{R}$, and "what am I to you?" as a role-evaluation operator $\hat{L}$.
>
> When both questions are evaluated in the exact same fixed context—rotation angle $\gamma = 0$—both matrices are diagonal in the same basis. Diagonal matrices always commute: $\hat{R}\hat{L} - \hat{L}\hat{R} = 0$. Asking rank then role gives the same result as asking role then rank.
>
> But human conversations don't stay in one basis. A late-night crisis or a weekend trip rotates the role frame by a unitary transformation $U(\gamma)$, turning $\hat{L}$ into $U(\gamma)^\dagger D_L U(\gamma)$. Now, order matters. Measuring rank first disturbs the role state; measuring role first disturbs the rank distribution. The commutator $[\hat{R}, \hat{L}]$ is no longer zero.
>
> At this point, RST invokes an established theorem of finite-dimensional Hilbert spaces—not an invention of dating theory—proved by H. P. Robertson in 1929 and tightened by Erwin Schrödinger in 1930:
>
> $$\Delta R \cdot \Delta L \;\ge\; B_S(\Psi) \;=\; \sqrt{\mathrm{Cov}_\Psi(\hat{R}, \hat{L})^2 + \kappa_R^2} \;\ge\; \frac{1}{2}\bigl|\langle[\hat{R}, \hat{L}]\rangle\bigr| = \kappa_R.$$
>
> Look at a concrete $2\times 2$ witness verified in Lean 4: with $U_2 = \frac{1}{5}\begin{psmallmatrix}3 & 4i \\ 4i & 3\end{psmallmatrix}$ and state $|\Psi_2\rangle = \frac{1}{5}(3, 4)^\top$, rank dispersion is $0.48$, role dispersion is about $0.997$, and their product hits $0.47852$—saturating Schrödinger's bound to the decimal, strictly above Robertson's commutator floor of $0.46080$.
>
> Across three thousand two hundred random states in dimensions two through five, zero states violate either inequality. When contexts fail to commute, rank clarity and role clarity cannot both go to zero at once.

---

## Scene 06 — The Poke Rule: Collapse vs. Exit (`05:25 – 06:22`, ~57s)

**[VISUAL]**: Editorial cutaway: a calm chat screen with a single message *"So what are we?"* and a blinking typing indicator (`latency spike τ_s`). Branch cleanly into two distinct mathematical diagrams:
(A) **Projective Selection**: $P_k|\Psi\rangle / \|P_k|\Psi\rangle\| = |e_k\rangle \otimes |G_k\rangle$ (Shannon entropy $H(\mathbf{w}) \to 0$).
(B) **Partner Exit & Renormalization**: $\mathbf{w} = (0.40, 0.35, 0.25)$; $G_2$ exits ($w_2 = 0.35$); surviving weights visibly rescale by $(1 - 0.35)^{-1}$ to $(0.6154, 0, 0.3846)$, followed by the $n=1$ edge case where $1 - w_1 = 0$ collapses to the empty state.

**[NARRATION]**:
> So what breaks the superposition?
>
> In RST, any direct status inquiry—*"so what are we?"*, a holiday scheduling collision, an ultimatum—is called a **poke**, denoted $\mathcal{P}$.
>
> Right after a poke arrives, there is often a brief latency spike: the twenty-minute typing indicator while the system tries to resolve two incompatible bases at once.
>
> What happens next isn't one single operation—it's two mathematically distinct branches that shouldn't be confused.
>
> In the first branch, **projective selection**, the focal agent commits to partner $k$ via orthogonal projection $P_k|\Psi\rangle / \|P_k|\Psi\rangle\|$ with probability $w_k$. Rank entropy drops abruptly to zero bits.
>
> In the second branch, the queried partner dislikes the answer and leaves. That isn't projection onto $G_k$—it's **subspace removal and renormalization**. Starting from $(0.40, 0.35, 0.25)$, if partner two walks out, the remaining weights rescale by $1 / (1 - 0.35)$ to $(0.615, 0, 0.385)$, preserving relative ratios—until $n = 1$, where removing the last partner leaves zero mass and an empty portfolio.

---

## Scene 07 — Drift, Cascades, and Optionality (`06:22 – 07:20`, ~58s)

**[VISUAL]**: Three crisp panels animated cleanly in sequence:
1. **Markov Drift**: 90-day trajectory plot (`fig_markov_drift`) + weekday/weekend/stress kernels showing $G_4$ reaching `0.3779` stroboscopic occupancy vs. `0.1458` static support score. Label: *Synthetic stochastic model*.
2. **Social-Graph Cascade**: 8-node friend graph (`G_soc`) where one poked node sends note-sharing edges ($p_{\mathrm{tx}}=0.72$), paired with the smooth finite-$n$ crossover curve (`29.33%` at $q=0.20$ near $q_{\mathrm{ref}}=0.1984$).
3. **Optionality**: $P(K \ge 2)$ curve rising with $n$, splitting from linear $np$ to sublinear budget cap $B_{\max}=3$, with an explicit **[Empirical Conjecture]** tag on $n(A)$.

**[NARRATION]**:
> Around that core algebra, the monograph adds three dynamical extensions.
>
> First, **Markov attention drift**. Switching across weekday, weekend, and stress transition matrices keeps attention oscillating—and separates time spent from structural importance. In the benchmark simulation, weekend inertia pushes partner four to thirty-eight percent of weekly occupancy, even though partner four ranks last in static emotional and practical support. Of course, simulating a Markov chain doesn't prove human attention is literally Markovian; it illustrates how routine schedule shifts sustain ambiguity.
>
> Second, **social-graph decoherence**. If partners share mutual friends, a local poke can propagate across acquaintance edges. While infinite-tree branching theory puts the unit-reproduction reference at edge density $q_{\mathrm{ref}} \approx 0.198$, an eight-person friend graph doesn't snap at a sharp phase transition—it climbs smoothly, already producing twenty-nine percent system-wide cascades right around $q = 0.20$.
>
> Third, **optionality**. Mathematically, the binomial probability of sustaining at least two concurrent connections increases strictly with pool size $n$, until daily time budgets cap active slots around three to five. Whether perceived attractiveness actually increases $n(A)$ in real populations remains an open empirical conjecture.

---

## Scene 08 — Conclusion & Epistemic Boundary (`07:20 – 08:05`, ~45s)

**[VISUAL]**: Clean three-column epistemic ledger showing:
- **Lean 4 Verified** (`20` modules, `44` targets, `0 sorry`, `0` custom axioms)
- **Deterministic Simulations** (`5` seeded experiments, `3,200` operator states, invariant tests)
- **Untested Empirical Hypotheses** (`H1`–`H4`, `conj:optionality`, zero human survey data collected)
Fade to crisp archival End Card: **The Rank-Role Uncertainty Principle** / *Relational Superposition Theory (v1.2)* / Monograph & Lean 4 formal proofs.

**[NARRATION]**:
> That honesty about boundaries is what holds the entire framework together.
>
> Twenty self-contained Lean 4 modules verify the finite-dimensional algebra, the `(0.99, 0.01)` distinction, the Schrödinger and Robertson bounds, and the discrete probability identities with zero unproven placeholders. Five deterministic simulations check the dynamics.
>
> Meanwhile, all four empirical predictions—from query-order asymmetry to option-supply mediation—remain pre-registered hypotheses awaiting real observational data.
>
> So the next time a simple question is met with a twenty-minute pause, you still won't know where you stand.
>
> But at least you'll know why the linear algebra doesn't commute.
