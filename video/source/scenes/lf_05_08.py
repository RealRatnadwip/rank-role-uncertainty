"""Long-form Manim scenes 05–08: Uncertainty, Poke Rule, Dynamics/Cascades/Optionality, and Conclusion."""

from __future__ import annotations

import csv
from pathlib import Path
import numpy as np
from manim import (
    Axes,
    Create,
    DashedLine,
    Dot,
    DOWN,
    FadeIn,
    FadeOut,
    Group,
    Indicate,
    LEFT,
    Line,
    MathTex,
    ORIGIN,
    RIGHT,
    ReplacementTransform,
    RoundedRectangle,
    Scene,
    Text,
    UP,
    VGroup,
    Write,
)

from source.components.editorial import (
    make_chat_bubble_card,
    make_citation_footer,
    make_end_card,
    make_epistemic_badge,
    make_section_header,
)
from source.components.math_viz import (
    make_operator_basis_diagram,
    make_social_graph,
    make_weight_bars,
)
from source.configuration.design_system import (
    ACCENT_AMBER,
    ACCENT_COBALT,
    ACCENT_CRIMSON,
    ACCENT_PLUM,
    ACCENT_TEAL,
    ACCENT_VERIFIED,
    BG_CHARCOAL,
    BORDER_HAIRLINE,
    FONT_MONO,
    FONT_SANS,
    FONT_SERIF,
    INK_DIM,
    INK_MUTED,
    INK_WHITE,
    PARTNER_COLORS,
    REPO_ROOT,
    SURFACE_DARK,
    SURFACE_ELEVATED,
)
from source.scenes.lf_01_04 import _safe_photo
from source.scenes.timing import SceneClock, get_scene_schedule

DATA_DIR = REPO_ROOT / "paper" / "data"


def _load_csv_cols(filename: str) -> dict[str, list[str]]:
    path = DATA_DIR / filename
    cols: dict[str, list[str]] = {}
    with path.open("r", newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for k in reader.fieldnames or []:
            cols[k] = []
        for row in reader:
            for k, v in row.items():
                cols[k].append(v)
    return cols


class Scene05Uncertainty(Scene):
    def construct(self) -> None:
        self.camera.background_color = BG_CHARCOAL
        dur, beats = get_scene_schedule("long_form", "scene05", 103.0)
        clk = SceneClock(self, dur, beats)

        header = make_section_header("04 // RANK-ROLE UNCERTAINTY", "Non-commuting contexts and the Robertson–Schrödinger bound", "ESTABLISHED MATH")
        header.to_edge(UP, buff=0.45).to_edge(LEFT, buff=0.85)
        footer = make_citation_footer("Ref: Robertson (1929); Schrödinger (1930); RST Sec. 4 · Verified: Robertson.lean")
        footer.to_edge(DOWN, buff=0.38).to_edge(LEFT, buff=0.85)
        clk.play(FadeIn(header), FadeIn(footer), run_time=0.9)

        # Beat 2: Two Hermitian operators
        clk.sync_to("s05_02")
        op_r_card = VGroup(
            Text('"Where do I stand?"', font=FONT_SANS, font_size=21, color=ACCENT_COBALT, weight="BOLD"),
            MathTex(r"\hat{R} = D_R = \operatorname{diag}(1, \dots, d)", font_size=28, color=INK_WHITE),
        ).arrange(DOWN, buff=0.14)
        op_l_card = VGroup(
            Text('"What am I to you?"', font=FONT_SANS, font_size=21, color=ACCENT_PLUM, weight="BOLD"),
            MathTex(r"\hat{L}(\gamma) = U(\gamma)^\dagger D_L U(\gamma)", font_size=28, color=INK_WHITE),
        ).arrange(DOWN, buff=0.14)
        ops_row = VGroup(op_r_card, op_l_card).arrange(RIGHT, buff=1.6).shift(UP * 1.25)
        clk.play(FadeIn(ops_row), run_time=1.2)

        # Beat 3: gamma = 0 commutes
        clk.sync_to("s05_03")
        diag0 = make_operator_basis_diagram(gamma_deg=0.0, radius=1.45).to_edge(LEFT, buff=1.3).shift(DOWN * 0.65)
        comm0_tex = MathTex(r"\gamma = 0 \;\implies\; [\hat{R}, D_L] = \hat{R}D_L - D_L\hat{R} = 0", font_size=30, color=ACCENT_VERIFIED)
        comm0_tex.to_edge(RIGHT, buff=1.1).shift(DOWN * 0.55)
        clk.play(FadeIn(diag0), Write(comm0_tex), run_time=1.3)

        # Beat 4–5: gamma > 0 rotates basis & fails to commute
        clk.sync_to("s05_04")
        diag_rot = make_operator_basis_diagram(gamma_deg=38.0, radius=1.45).move_to(diag0.get_center())
        comm_nz = MathTex(r"\gamma \neq 0 \;\implies\; \hat{R}\hat{L} \neq \hat{L}\hat{R} \quad ([\hat{R},\hat{L}] \neq 0)", font_size=30, color=ACCENT_AMBER)
        comm_nz.move_to(comm0_tex.get_center())
        clk.play(ReplacementTransform(diag0, diag_rot), ReplacementTransform(comm0_tex, comm_nz), run_time=1.4)

        clk.sync_to("s05_05")
        order_box = Text("Order matters:  R(L|Ψ⟩)  ≠  L(R|Ψ⟩)", font=FONT_MONO, font_size=19, color=INK_WHITE)
        order_box.next_to(comm_nz, DOWN, buff=0.35)
        clk.play(FadeIn(order_box), run_time=0.8)

        # Beat 6–7: Robertson (1929) archival citation + Schrodinger (1930) portrait + bound
        clk.sync_to("s05_06")
        clk.play(FadeOut(ops_row), FadeOut(diag_rot), FadeOut(comm_nz), FadeOut(order_box), run_time=0.65)

        rob_card_bg = RoundedRectangle(width=4.3, height=2.55, corner_radius=0.06, stroke_color=BORDER_HAIRLINE, stroke_width=1.4, fill_color=SURFACE_DARK, fill_opacity=0.96)
        rob_card_txt = VGroup(
            Text("PHYSICAL REVIEW  ·  VOL. 34", font=FONT_MONO, font_size=14, color=ACCENT_COBALT, weight="BOLD"),
            Text("H. P. Robertson (1929)", font=FONT_SERIF, font_size=24, color=INK_WHITE, weight="BOLD"),
            Text('"The Uncertainty Principle"', font=FONT_SANS, font_size=18, color=INK_MUTED),
            Text("pp. 163–164 · Commutator floor", font=FONT_MONO, font_size=13, color=INK_DIM),
        ).arrange(DOWN, buff=0.14).move_to(rob_card_bg.get_center())
        p_rob = VGroup(rob_card_bg, rob_card_txt)
        p_sch = _safe_photo("schrodinger.jpg", width=2.1, caption="Erwin Schrödinger (1930)", subcaption="Covariance tightening")
        portraits = Group(p_rob, p_sch).arrange(RIGHT, buff=0.85).shift(UP * 1.1)
        clk.play(FadeIn(portraits), run_time=1.1)

        clk.sync_to("s05_07")
        ineq_tex = MathTex(
            r"\Delta R \cdot \Delta L \;\ge\; B_S(\Psi) = \sqrt{\mathrm{Cov}_\Psi(\hat{R},\hat{L})^2 + \kappa_R^2} \;\ge\; \frac{1}{2}\bigl|\langle[\hat{R},\hat{L}]\rangle\bigr| = \kappa_R",
            font_size=28,
            color=INK_WHITE,
        )
        if ineq_tex.width > 12.2:
            ineq_tex.scale_to_fit_width(12.2)
        ineq_tex.next_to(portraits, DOWN, buff=0.45)
        ineq_box = RoundedRectangle(
            width=ineq_tex.width + 0.55, height=ineq_tex.height + 0.42, corner_radius=0.08,
            stroke_color=ACCENT_COBALT, stroke_width=1.6, fill_color=SURFACE_DARK, fill_opacity=0.95,
        ).move_to(ineq_tex.get_center())
        clk.play(FadeIn(ineq_box), Write(ineq_tex), run_time=1.8)

        # Beat 8–9: Exact 2x2 witness + 3,200-sample sweep plot
        clk.sync_to("s05_08")
        clk.play(FadeOut(portraits), VGroup(ineq_box, ineq_tex).animate.scale(0.84).to_edge(UP, buff=1.52), run_time=0.8)

        witness_left = VGroup(
            Text("Lean-Verified 2×2 Witness (Robertson.lean)", font=FONT_MONO, font_size=16, color=ACCENT_VERIFIED, weight="BOLD"),
            MathTex(r"U_2 = \frac{1}{5}\begin{pmatrix} 3 & 4i \\ 4i & 3 \end{pmatrix},\quad |\Psi_2\rangle = \frac{1}{5}\begin{pmatrix} 3 \\ 4 \end{pmatrix}", font_size=26, color=INK_WHITE),
            MathTex(r"\Delta R = 0.48,\quad \Delta L \approx 0.9969", font_size=25, color=INK_MUTED),
            MathTex(r"\Delta R \cdot \Delta L = B_S \approx 0.47852 > \kappa_R = 0.46080", font_size=26, color=ACCENT_COBALT),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.22).to_edge(LEFT, buff=0.95).shift(DOWN * 0.75)

        clk.play(FadeIn(witness_left, lag_ratio=0.15), run_time=1.8)

        # Real 3,200-sample scatter from paper/data/uncertainty_sweep.csv
        clk.sync_to("s05_09")
        cols = _load_csv_cols("uncertainty_sweep.csv")
        bs_vals = np.array(cols["schrodinger_bound"], dtype=float)
        prod_vals = np.array(cols["product"], dtype=float)
        gammas = np.array(cols["gamma"], dtype=float)
        # Subsample cleanly to ~360 representative dots across all gamma values for crisp vector rendering
        step = max(1, len(bs_vals) // 360)
        axes = Axes(
            x_range=[0, 1.5, 0.5],
            y_range=[0, 1.8, 0.6],
            x_length=4.5,
            y_length=3.1,
            axis_config={"color": INK_MUTED, "stroke_width": 1.4, "include_tip": False},
        ).to_edge(RIGHT, buff=0.95).shift(DOWN * 0.78)
        x_lbl = MathTex(r"B_S", font_size=20, color=INK_MUTED).next_to(axes.x_axis, DOWN, buff=0.12)
        y_lbl = MathTex(r"\Delta R \cdot \Delta L", font_size=20, color=INK_MUTED).next_to(axes.y_axis, LEFT, buff=0.12)
        diag_line = DashedLine(axes.c2p(0, 0), axes.c2p(1.45, 1.45), color=INK_WHITE, stroke_width=1.4)
        dots = VGroup()
        cmap = {0.0: INK_DIM, 0.25: ACCENT_TEAL, 0.75: ACCENT_COBALT, 1.5: ACCENT_PLUM}
        for bx, py, g in zip(bs_vals[::step], prod_vals[::step], gammas[::step]):
            if bx <= 1.5 and py <= 1.8:
                dots.add(Dot(axes.c2p(bx, py), radius=0.025, color=cmap.get(round(float(g), 2), ACCENT_COBALT), fill_opacity=0.72))
        sweep_cap = Text("3,200 Haar states · 0 violations", font=FONT_MONO, font_size=15, color=ACCENT_VERIFIED)
        sweep_cap.next_to(axes, UP, buff=0.16)
        clk.play(FadeIn(axes), FadeIn(x_lbl), FadeIn(y_lbl), Create(diag_line), FadeIn(dots), FadeIn(sweep_cap), run_time=1.8)

        clk.finish()
        self.play(FadeOut(*self.mobjects), run_time=0.45)


class Scene06PokeRule(Scene):
    def construct(self) -> None:
        self.camera.background_color = BG_CHARCOAL
        dur, beats = get_scene_schedule("long_form", "scene06", 57.0)
        clk = SceneClock(self, dur, beats)

        header = make_section_header("05 // THE POKE RULE", "Projective collapse vs. partner exit renormalization", "BEHAVIORAL ASSUMPTION")
        header.to_edge(UP, buff=0.45).to_edge(LEFT, buff=0.85)
        footer = make_citation_footer("Ref: RST Sec. 6 (prin:poke-rule, prop:renormalization) · Projection.lean & Normalization.lean")
        footer.to_edge(DOWN, buff=0.38).to_edge(LEFT, buff=0.85)
        clk.play(FadeIn(header), FadeIn(footer), run_time=0.8)

        # Beat 2–3: Poke arrival + typing latency
        clk.sync_to("s06_02")
        chat = make_chat_bubble_card("So what are we?", timestamp="23:41", show_typing=True, width=5.2).shift(UP * 0.65)
        poke_eq = MathTex(r"\text{Poke } \mathcal{P} \;\longrightarrow\; \text{Silence phase } \tau_s", font_size=28, color=ACCENT_AMBER)
        poke_eq.next_to(chat, DOWN, buff=0.32)
        clk.play(FadeIn(chat), Write(poke_eq), run_time=1.2)

        clk.sync_to("s06_03")
        dots = chat[5]
        for _ in range(3):
            clk.play(dots[0].animate.set_opacity(0.25), dots[1].animate.set_opacity(1.0), run_time=0.3)
            clk.play(dots[1].animate.set_opacity(0.25), dots[2].animate.set_opacity(1.0), run_time=0.3)

        # Beat 4–6: Two distinct branches side by side
        clk.sync_to("s06_04")
        clk.play(FadeOut(chat), FadeOut(poke_eq), run_time=0.6)

        # Left branch: Projective selection
        b1_box = RoundedRectangle(width=5.7, height=4.0, corner_radius=0.10, stroke_color=ACCENT_COBALT, stroke_width=1.6, fill_color=SURFACE_DARK, fill_opacity=0.95)
        b1_box.to_edge(LEFT, buff=0.9).shift(DOWN * 0.35)
        b1_hdr = Text("BRANCH 1: PROJECTIVE SELECTION", font=FONT_MONO, font_size=16, color=ACCENT_COBALT, weight="BOLD")
        b1_hdr.move_to(b1_box.get_top() + DOWN * 0.38)
        b1_eq = MathTex(r"|\Psi\rangle \;\xrightarrow{\mathcal{P}\to k}\; \frac{P_k|\Psi\rangle}{\|P_k|\Psi\rangle\|} = |e_k\rangle \otimes |G_k\rangle", font_size=23, color=INK_WHITE)
        b1_eq.next_to(b1_hdr, DOWN, buff=0.30)
        b1_prob = MathTex(r"\mathbb{P}(G_k) = w_k, \qquad H(\mathbf{w}) \to 0\text{ bits}", font_size=23, color=INK_MUTED)
        b1_prob.next_to(b1_eq, DOWN, buff=0.25)
        b1_bars, _ = make_weight_bars(["G1", "G2", "G3"], [1.00, 0.00, 0.00], bar_max_width=3.2, bar_height=0.30, row_buff=0.14)
        b1_bars.next_to(b1_prob, DOWN, buff=0.32)
        b1_group = VGroup(b1_box, b1_hdr, b1_eq, b1_prob, b1_bars)

        # Right branch: Partner exit & renormalization
        b2_box = RoundedRectangle(width=5.7, height=4.0, corner_radius=0.10, stroke_color=ACCENT_PLUM, stroke_width=1.6, fill_color=SURFACE_DARK, fill_opacity=0.95)
        b2_box.to_edge(RIGHT, buff=0.9).shift(DOWN * 0.35)
        b2_hdr = Text("BRANCH 2: EXIT RENORMALIZATION", font=FONT_MONO, font_size=16, color=ACCENT_PLUM, weight="BOLD")
        b2_hdr.move_to(b2_box.get_top() + DOWN * 0.38)
        b2_eq = MathTex(r"w'_i = \frac{w_i}{1 - w_k} \quad (i \neq k,\; w_k < 1)", font_size=24, color=INK_WHITE)
        b2_eq.next_to(b2_hdr, DOWN, buff=0.30)
        b2_bars_pre, _ = make_weight_bars(["G1", "G2", "G3"], [0.40, 0.35, 0.25], bar_max_width=3.2, bar_height=0.30, row_buff=0.14)
        b2_bars_pre.next_to(b2_eq, DOWN, buff=0.48)
        b2_note = Text("G2 exits (0.35) → survivors rescale to sum = 1", font=FONT_MONO, font_size=13, color=INK_MUTED)
        b2_note.next_to(b2_bars_pre, DOWN, buff=0.24)

        clk.sync_to("s06_05", lead=0.2)
        clk.play(FadeIn(b1_group), run_time=1.3)

        clk.sync_to("s06_06", lead=0.2)
        clk.play(FadeIn(b2_box), FadeIn(b2_hdr), Write(b2_eq), FadeIn(b2_bars_pre), FadeIn(b2_note), run_time=1.3)
        b2_bars_post, _ = make_weight_bars(["G1", "G2", "G3"], [0.6154, 0.00, 0.3846], bar_max_width=3.2, bar_height=0.30, row_buff=0.14)
        b2_bars_post.move_to(b2_bars_pre.get_center())
        n1_note = Text("Boundary n = 1: w_1 = 1 ⇒ empty portfolio ∅", font=FONT_MONO, font_size=13, color=ACCENT_AMBER)
        n1_note.move_to(b2_note.get_center())
        clk.play(ReplacementTransform(b2_bars_pre, b2_bars_post), ReplacementTransform(b2_note, n1_note), run_time=1.3)

        clk.finish()
        self.play(FadeOut(*self.mobjects), run_time=0.45)


class Scene07DynamicsOptionality(Scene):
    def construct(self) -> None:
        self.camera.background_color = BG_CHARCOAL
        dur, beats = get_scene_schedule("long_form", "scene07", 58.0)
        clk = SceneClock(self, dur, beats)

        header = make_section_header("06 // DYNAMICS, CASCADES & OPTIONALITY", "Temporal drift, finite-graph decoherence, and supply limits", "SYNTHETIC SIMULATION")
        header.to_edge(UP, buff=0.45).to_edge(LEFT, buff=0.85)
        footer = make_citation_footer("Seeds: 202601 (Markov), 202603 (Cascade n=8), 202602 (Optionality B_max=3)")
        footer.to_edge(DOWN, buff=0.38).to_edge(LEFT, buff=0.85)
        clk.play(FadeIn(header), FadeIn(footer), run_time=0.9)

        # Panel 1: Markov 90-day drift
        clk.sync_to("s07_02")
        m_cols = _load_csv_cols("markov_drift.csv")
        days = np.array(m_cols["day"], dtype=float)
        ax_m = Axes(x_range=[0, 90, 30], y_range=[0, 0.75, 0.25], x_length=6.4, y_length=3.3, axis_config={"color": INK_MUTED, "include_tip": False})
        ax_m.to_edge(LEFT, buff=1.0).shift(DOWN * 0.45)
        curves_m = VGroup()
        for idx, key in enumerate(["w1", "w2", "w3", "w4"]):
            vals = np.array(m_cols[key], dtype=float)
            pts = [ax_m.c2p(float(d), float(v)) for d, v in zip(days[::2], vals[::2])]
            ln = VGroup(*[Line(pts[k], pts[k + 1], stroke_color=PARTNER_COLORS[idx], stroke_width=2.1) for k in range(len(pts) - 1)])
            curves_m.add(ln)
        m_title = Text("1. Periodic Markov Drift (90 days, α = 0.16)", font=FONT_MONO, font_size=18, color=INK_WHITE, weight="BOLD")
        m_title.next_to(ax_m, UP, aligned_edge=LEFT, buff=0.22)
        m_call = VGroup(
            Text("G4 weekly occupancy: 0.3779", font=FONT_MONO, font_size=17, color=ACCENT_AMBER, weight="BOLD"),
            Text("G4 static support score: 0.1458", font=FONT_MONO, font_size=17, color=INK_MUTED),
            Text("Model illustration only — not proof\nthat human attention is Markovian.", font=FONT_SANS, font_size=17, color=INK_DIM, line_spacing=1.2),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.20).next_to(ax_m, RIGHT, buff=0.65)
        clk.play(FadeIn(ax_m), FadeIn(m_title), FadeIn(curves_m), FadeIn(m_call), run_time=1.8)

        # Panel 2: Social-graph cascade (n = 8)
        clk.sync_to("s07_04")
        clk.play(FadeOut(ax_m), FadeOut(m_title), FadeOut(curves_m), FadeOut(m_call), run_time=0.6)

        g_viz, _, _ = make_social_graph(n=8, poked_node=0, informed_nodes={1, 2, 4, 7}, radius=1.55)
        g_viz.to_edge(LEFT, buff=1.15).shift(DOWN * 0.45)
        c_cols = _load_csv_cols("cascade_percolation.csv")
        q_arr = np.array(c_cols["edge_density_q"], dtype=float)
        er_arr = np.array(c_cols["cascade_erdos_renyi"], dtype=float)
        ax_c = Axes(x_range=[0, 1.0, 0.2], y_range=[0, 1.05, 0.25], x_length=5.5, y_length=3.1, axis_config={"color": INK_MUTED, "include_tip": False})
        ax_c.to_edge(RIGHT, buff=1.0).shift(DOWN * 0.45)
        pts_c = [ax_c.c2p(float(q), float(p)) for q, p in zip(q_arr, er_arr)]
        curve_c = VGroup(*[Line(pts_c[k], pts_c[k + 1], stroke_color=ACCENT_AMBER, stroke_width=2.6) for k in range(len(pts_c) - 1)])
        qref_line = DashedLine(ax_c.c2p(0.1984, 0), ax_c.c2p(0.1984, 1.0), color=ACCENT_TEAL, stroke_width=1.6)
        c_lbl = Text("2. Finite n = 8 Percolation Crossover (no sharp jump)\nq_ref = 0.1984 (R0=1)  ·  29.3% cascade already at q = 0.20", font=FONT_MONO, font_size=15, color=INK_WHITE, line_spacing=1.2)
        c_lbl.next_to(ax_c, UP, aligned_edge=LEFT, buff=0.20)
        clk.play(FadeIn(g_viz), FadeIn(ax_c), Create(curve_c), Create(qref_line), FadeIn(c_lbl), run_time=1.8)

        # Panel 3: Optionality & Budget Cap
        clk.sync_to("s07_05")
        clk.play(FadeOut(g_viz), FadeOut(ax_c), FadeOut(curve_c), FadeOut(qref_line), FadeOut(c_lbl), run_time=0.6)

        o_cols = _load_csv_cols("optionality_heterogeneity.csv")
        n_arr = np.array(o_cols["n_partners"], dtype=float)
        hom_arr = np.array(o_cols["homog_exact"], dtype=float)
        cap_arr = np.array(o_cols["budget_neg_corr"], dtype=float)
        ax_o = Axes(x_range=[1, 10, 3], y_range=[0, 1.05, 0.25], x_length=5.8, y_length=3.2, axis_config={"color": INK_MUTED, "include_tip": False})
        ax_o.to_edge(LEFT, buff=1.0).shift(DOWN * 0.45)
        pts_h = [ax_o.c2p(float(n), float(v)) for n, v in zip(n_arr, hom_arr)]
        pts_cap = [ax_o.c2p(float(n), float(v)) for n, v in zip(n_arr, cap_arr)]
        ln_h = VGroup(*[Line(pts_h[k], pts_h[k + 1], stroke_color=ACCENT_COBALT, stroke_width=2.6) for k in range(len(pts_h) - 1)])
        ln_cap = VGroup(*[Line(pts_cap[k], pts_cap[k + 1], stroke_color=ACCENT_AMBER, stroke_width=2.6) for k in range(len(pts_cap) - 1)])

        o_info = VGroup(
            make_epistemic_badge("EMPIRICAL HYPOTHESIS"),
            MathTex(r"P_{\mathrm{sup}}(n,p) = 1 - (1-p)^n - np(1-p)^{n-1}", font_size=24, color=INK_WHITE),
            Text("• Binomial monotonicity in n is proved (Binomial.lean)", font=FONT_SANS, font_size=17, color=ACCENT_VERIFIED),
            Text("• Time budget B_max = 3 caps mean kept partners (3.49 vs 4.50)", font=FONT_SANS, font_size=17, color=ACCENT_AMBER),
            Text("• Whether attractiveness A raises n(A) remains untested.", font=FONT_SANS, font_size=17, color=INK_MUTED),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.22).next_to(ax_o, RIGHT, buff=0.55)
        if o_info.width > 5.8:
            o_info.scale_to_fit_width(5.8)

        clk.play(FadeIn(ax_o), Create(ln_h), Create(ln_cap), FadeIn(o_info), run_time=1.8)
        clk.finish()
        self.play(FadeOut(*self.mobjects), run_time=0.45)


class Scene08Conclusion(Scene):
    def construct(self) -> None:
        self.camera.background_color = BG_CHARCOAL
        dur, beats = get_scene_schedule("long_form", "scene08", 45.0)
        clk = SceneClock(self, dur, beats)

        header = make_section_header("07 // VERIFICATION & BOUNDARIES", "What the mathematics establishes—and what stays open", None)
        header.to_edge(UP, buff=0.45).to_edge(LEFT, buff=0.85)
        clk.play(FadeIn(header), run_time=0.9)

        # Three-column audit cards
        cols_data = [
            ("LEAN 4 VERIFIED", ACCENT_VERIFIED, [
                "20 self-contained modules",
                "44 build targets · 0 sorry",
                "w99 vs SharedMaximum",
                "Schrödinger & Robertson",
                "Binomial & renormalization",
            ]),
            ("DETERMINISTIC SIMS", ACCENT_TEAL, [
                "5 PCG64-seeded sweeps",
                "4×5 Dirichlet rank reversal",
                "3,200 Haar states: 0 violations",
                "12-state Markov & B_max = 3",
                "n = 8 finite cascades",
            ]),
            ("OPEN HYPOTHESES", ACCENT_AMBER, [
                "H1: Option-supply mediation",
                "H2: R→L vs L→R query order",
                "H3: Friend-density collapse",
                "H4: Cadence vs stated rank",
                "Zero human data collected",
            ]),
        ]
        cards = VGroup()
        for title, col, items in cols_data:
            box = RoundedRectangle(width=3.85, height=3.45, corner_radius=0.10, stroke_color=col, stroke_width=1.5, fill_color=SURFACE_DARK, fill_opacity=0.96)
            hdr = Text(title, font=FONT_MONO, font_size=16, color=col, weight="BOLD").move_to(box.get_top() + DOWN * 0.42)
            bullets = VGroup(*[Text(f"· {it}", font=FONT_SANS, font_size=16, color=INK_WHITE) for it in items]).arrange(DOWN, aligned_edge=LEFT, buff=0.18)
            bullets.next_to(hdr, DOWN, buff=0.30)
            if bullets.width > 3.45:
                bullets.scale_to_fit_width(3.45)
            cards.add(VGroup(box, hdr, bullets))
        cards.arrange(RIGHT, buff=0.35).shift(DOWN * 0.30)

        clk.sync_to("s08_02", lead=0.2)
        clk.play(FadeIn(cards[0], shift=UP * 0.12), FadeIn(cards[1], shift=UP * 0.12), run_time=1.3)
        clk.sync_to("s08_03", lead=0.2)
        clk.play(FadeIn(cards[2], shift=UP * 0.12), run_time=1.1)

        clk.sync_to("s08_04")
        closing_line = Text(
            "You still won't know where you stand —\nbut at least you'll know why the linear algebra doesn't commute.",
            font=FONT_SERIF,
            font_size=26,
            color=INK_WHITE,
            slant="ITALIC",
            line_spacing=1.25,
        )
        clk.play(FadeOut(cards), FadeOut(header), FadeIn(closing_line), run_time=1.0)

        clk.sync_to("s08_05")
        end_card = make_end_card(is_vertical=False)
        clk.play(FadeOut(closing_line), FadeIn(end_card, shift=UP * 0.12), run_time=1.2)
        clk.finish()
