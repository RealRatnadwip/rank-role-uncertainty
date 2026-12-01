"""Long-form Manim scenes 01–04: Cold Open, Single Ranking Failure, Role Matrices, and Superposition / w99."""

from __future__ import annotations

import numpy as np
from manim import (
    DOWN,
    LEFT,
    ORIGIN,
    RIGHT,
    UP,
    Arrow,
    Circle,
    Create,
    CurvedArrow,
    FadeIn,
    FadeOut,
    Group,
    Indicate,
    LaggedStart,
    Line,
    MathTex,
    ReplacementTransform,
    RoundedRectangle,
    Scene,
    SurroundingRectangle,
    Text,
    Transform,
    VGroup,
    Write,
)

from source.components.editorial import (
    make_chat_bubble_card,
    make_citation_footer,
    make_epistemic_badge,
    make_framed_photo,
    make_section_header,
)
from source.components.math_viz import make_role_matrix_table, make_weight_bars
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
    IMAGES_DIR,
    INK_DIM,
    INK_MUTED,
    INK_WHITE,
    PARTNER_COLORS,
    SURFACE_DARK,
    SURFACE_ELEVATED,
)
from source.scenes.timing import SceneClock, get_scene_schedule


def _safe_photo(filename: str, width: float, caption: str | None = None, subcaption: str | None = None):
    p = IMAGES_DIR / filename
    if p.exists():
        return make_framed_photo(p, target_width=width, caption=caption, subcaption=subcaption)
    # Clean editorial placeholder plate if offline asset was unavailable
    box = RoundedRectangle(
        width=width,
        height=width * 0.66,
        corner_radius=0.06,
        stroke_color=BORDER_HAIRLINE,
        stroke_width=1.4,
        fill_color=SURFACE_DARK,
        fill_opacity=1.0,
    )
    lbl = Text(caption or filename, font=FONT_MONO, font_size=16, color=INK_MUTED).move_to(box.get_center())
    return VGroup(box, lbl)


class Scene01ColdOpen(Scene):
    def construct(self) -> None:
        self.camera.background_color = BG_CHARCOAL
        dur, beats = get_scene_schedule("long_form", "scene01", 38.0)
        clk = SceneClock(self, dur, beats)

        # Beat 1: The supposed secret list
        photo_cafe = _safe_photo("cafe_table_coffee.jpg", width=4.6)
        photo_cafe.to_edge(LEFT, buff=0.95).shift(UP * 0.2)

        list_title = Text("THE ASSUMED LIST", font=FONT_MONO, font_size=18, color=INK_MUTED)
        ladder_rows = VGroup()
        for rank_i, label in [(1, "First choice"), (2, "Second choice"), (3, "Third choice"), (4, "Runner-up")]:
            row_box = RoundedRectangle(
                width=4.6, height=0.68, corner_radius=0.07,
                stroke_color=BORDER_HAIRLINE, stroke_width=1.2, fill_color=SURFACE_DARK, fill_opacity=0.95,
            )
            num = Text(f"#{rank_i}", font=FONT_MONO, font_size=22, color=ACCENT_COBALT if rank_i == 1 else INK_MUTED, weight="BOLD")
            txt = Text(label, font=FONT_SANS, font_size=20, color=INK_WHITE if rank_i == 1 else INK_MUTED)
            num.align_to(row_box, LEFT).shift(RIGHT * 0.25)
            txt.next_to(num, RIGHT, buff=0.35)
            ladder_rows.add(VGroup(row_box, num, txt))
        ladder_rows.arrange(DOWN, buff=0.18)
        list_panel = VGroup(list_title, ladder_rows).arrange(DOWN, aligned_edge=LEFT, buff=0.24)
        list_panel.to_edge(RIGHT, buff=1.1).shift(UP * 0.15)

        clk.play(FadeIn(photo_cafe, shift=UP * 0.15), FadeIn(list_title), run_time=1.0)
        clk.play(LaggedStart(*[FadeIn(r, shift=RIGHT * 0.15) for r in ladder_rows], lag_ratio=0.18), run_time=1.4)

        clk.sync_to("s01_03")
        strike = Line(list_panel.get_left() + LEFT * 0.1, list_panel.get_right() + RIGHT * 0.1, color=ACCENT_CRIMSON, stroke_width=2.6)
        q_mark = Text("Hidden list — or no list?", font=FONT_SERIF, font_size=26, color=ACCENT_AMBER, slant="ITALIC")
        q_mark.next_to(list_panel, DOWN, buff=0.35)
        clk.play(Create(strike), FadeIn(q_mark, shift=UP * 0.1), run_time=0.9)

        # Beat 2: Functional time allocation cards
        clk.sync_to("s01_04")
        photo_night = _safe_photo("friends_cafe_group.jpg", width=3.9)
        photo_night.move_to(photo_cafe.get_center())
        clk.play(
            FadeOut(list_panel), FadeOut(strike), FadeOut(q_mark),
            FadeOut(photo_cafe), FadeIn(photo_night),
            run_time=0.9,
        )

        jobs = [
            ("G1", "Weekend dinners", "Public visibility", ACCENT_COBALT),
            ("G2", "2:14 a.m. voice notes", "Emotional support", ACCENT_PLUM),
            ("G3", "Logistics & errands", "Practical help", ACCENT_TEAL),
            ("G4", "Every-few-weeks check-in", "Reserve contingency", ACCENT_AMBER),
        ]
        job_cards = VGroup()
        for gid, role_desc, sub_desc, col in jobs:
            card = RoundedRectangle(
                width=5.4, height=0.88, corner_radius=0.08,
                stroke_color=col, stroke_width=1.5, fill_color=SURFACE_DARK, fill_opacity=0.96,
            )
            tag = Text(gid, font=FONT_MONO, font_size=22, color=col, weight="BOLD")
            main_t = Text(role_desc, font=FONT_SANS, font_size=21, color=INK_WHITE, weight="MEDIUM")
            sub_t = Text(sub_desc, font=FONT_MONO, font_size=14, color=INK_MUTED)
            tag.align_to(card, LEFT).shift(RIGHT * 0.28)
            main_t.next_to(tag, RIGHT, buff=0.32).shift(UP * 0.13)
            sub_t.next_to(main_t, DOWN, aligned_edge=LEFT, buff=0.05)
            job_cards.add(VGroup(card, tag, main_t, sub_t))
        job_cards.arrange(DOWN, buff=0.18).to_edge(RIGHT, buff=0.95).shift(UP * 0.1)

        clk.sync_to("s01_05", lead=0.2)
        clk.play(FadeIn(job_cards[0], shift=LEFT * 0.2), FadeIn(job_cards[1], shift=LEFT * 0.2), run_time=1.0)
        clk.sync_to("s01_06", lead=0.2)
        clk.play(FadeIn(job_cards[2], shift=LEFT * 0.2), FadeIn(job_cards[3], shift=LEFT * 0.2), run_time=1.0)

        # Beat 3: The question and the freeze
        clk.sync_to("s01_07", lead=0.1)
        chat = make_chat_bubble_card("So what are we?", timestamp="02:14", show_typing=True, width=5.4)
        chat.move_to(ORIGIN).shift(UP * 0.25)
        clk.play(FadeOut(photo_night), FadeOut(job_cards), FadeIn(chat, scale=0.96), run_time=0.8)

        # Blink typing dots briefly then freeze on the pause
        dots = chat[5]
        for _ in range(2):
            clk.play(dots[0].animate.set_opacity(0.25), dots[1].animate.set_opacity(1.0), run_time=0.35)
            clk.play(dots[1].animate.set_opacity(0.25), dots[2].animate.set_opacity(1.0), run_time=0.35)
        clk.play(dots[0].animate.set_opacity(0.85), dots[1].animate.set_opacity(0.85), dots[2].animate.set_opacity(0.85), run_time=0.25)

        clk.sync_to("s01_08")
        title_tease = Text(
            "The Mathematics of Not Being Someone's First Choice",
            font=FONT_SERIF,
            font_size=32,
            color=INK_WHITE,
            weight="BOLD",
        )
        title_tease.next_to(chat, DOWN, buff=0.55)
        clk.play(FadeIn(title_tease, shift=UP * 0.15), run_time=1.0)
        clk.finish()
        self.play(FadeOut(chat), FadeOut(title_tease), run_time=0.5)


class Scene02SingleRank(Scene):
    def construct(self) -> None:
        self.camera.background_color = BG_CHARCOAL
        dur, beats = get_scene_schedule("long_form", "scene02", 50.0)
        clk = SceneClock(self, dur, beats)

        header = make_section_header("01 // CLASSICAL ORDER THEORY", "Why a single ranking breaks", "ESTABLISHED MATH")
        header.to_edge(UP, buff=0.45).to_edge(LEFT, buff=0.85)
        footer = make_citation_footer("Ref: Gale & Shapley (1962); Arrow (1963); RST Sec. 2 (prop:order-failure)")
        footer.to_edge(DOWN, buff=0.38).to_edge(LEFT, buff=0.85)

        # Left side: 1D total order + optional archival catalog frame
        catalog = _safe_photo("card_catalog.jpg", width=3.2, caption="Gale & Shapley (1962)", subcaption="Strict Total Order")
        catalog.to_edge(LEFT, buff=0.9).shift(DOWN * 0.2)

        order_eq = MathTex(r"\rho : \mathcal{G} \xrightarrow{\;\sim\;} \{1, 2, 3, 4\}", color=INK_WHITE, font_size=34)
        order_eq.next_to(catalog, RIGHT, buff=0.85).shift(UP * 1.1)

        clk.play(FadeIn(header), FadeIn(footer), FadeIn(catalog), Write(order_eq), run_time=1.3)

        # Beat 2: Multi-role Pareto incomparability
        clk.sync_to("s02_03")
        clk.play(FadeOut(catalog), order_eq.animate.to_edge(LEFT, buff=0.95).shift(UP * 0.55), run_time=0.8)

        # 3 partners peaking on 3 disjoint criteria
        partners_data = [
            ("G1", [0.90, 0.25, 0.20], ACCENT_COBALT),
            ("G2", [0.22, 0.92, 0.25], ACCENT_PLUM),
            ("G3", [0.20, 0.24, 0.88], ACCENT_TEAL),
        ]
        role_names = ["r1 Vis", "r2 Emot", "r3 Prac"]
        chart_group = VGroup()
        for idx, (pname, vals, col) in enumerate(partners_data):
            p_lbl = Text(pname, font=FONT_MONO, font_size=22, color=col, weight="BOLD")
            bars = VGroup()
            for r_i, (rname, val) in enumerate(zip(role_names, vals)):
                bg = RoundedRectangle(width=1.55, height=0.26, corner_radius=0.04, stroke_color=BORDER_HAIRLINE, stroke_width=1.0, fill_color=SURFACE_DARK, fill_opacity=1)
                fill = RoundedRectangle(width=max(0.05, 1.55 * val), height=0.22, corner_radius=0.03, stroke_width=0, fill_color=col, fill_opacity=0.92 if val > 0.5 else 0.42)
                fill.align_to(bg, LEFT).shift(RIGHT * 0.02)
                rl = Text(rname, font=FONT_MONO, font_size=13, color=INK_MUTED)
                rl.next_to(bg, LEFT, buff=0.12)
                bars.add(VGroup(rl, bg, fill))
            bars.arrange(DOWN, buff=0.08)
            p_lbl.next_to(bars, UP, aligned_edge=LEFT, buff=0.14)
            chart_group.add(VGroup(p_lbl, bars))
        chart_group.arrange(RIGHT, buff=0.65).shift(DOWN * 0.35 + RIGHT * 0.3)

        incomp_tex = MathTex(
            r"\mathbf{u}(G_1) \not\ge \mathbf{u}(G_2),\quad \mathbf{u}(G_2) \not\ge \mathbf{u}(G_3)",
            color=ACCENT_AMBER,
            font_size=30,
        )
        incomp_tex.next_to(chart_group, UP, buff=0.38)

        clk.sync_to("s02_04", lead=0.2)
        clk.play(FadeIn(chart_group), Write(incomp_tex), run_time=1.3)

        clk.sync_to("s02_05")
        warn_lbl = Text("Pareto-incomparable: 1D projection discards peak structure", font=FONT_SANS, font_size=20, color=INK_MUTED)
        warn_lbl.next_to(chart_group, DOWN, buff=0.35)
        clk.play(FadeIn(warn_lbl), run_time=0.8)

        # Beat 3: Condorcet cycle
        clk.sync_to("s02_06")
        clk.play(FadeOut(chart_group), FadeOut(incomp_tex), FadeOut(warn_lbl), FadeOut(order_eq), run_time=0.7)

        cyc_mat = MathTex(
            r"U_{\mathrm{cyc}} = \begin{pmatrix} 3 & 1 & 2 \\ 2 & 3 & 1 \\ 1 & 2 & 3 \end{pmatrix}",
            font_size=38,
            color=INK_WHITE,
        ).to_edge(LEFT, buff=1.3).shift(DOWN * 0.15)
        cyc_cap = Text("3 contexts: Weekday, Friday, Saturday", font=FONT_MONO, font_size=16, color=INK_MUTED)
        cyc_cap.next_to(cyc_mat, DOWN, buff=0.28)

        # Triangle cycle diagram on the right
        r_cyc = 1.65
        pts = [
            np.array([0, r_cyc, 0]),
            np.array([r_cyc * np.sin(2 * np.pi / 3), r_cyc * np.cos(2 * np.pi / 3), 0]),
            np.array([-r_cyc * np.sin(2 * np.pi / 3), r_cyc * np.cos(2 * np.pi / 3), 0]),
        ]
        tri_center = RIGHT * 2.5 + DOWN * 0.15
        nodes = VGroup()
        for idx, (pt, col) in enumerate(zip(pts, [ACCENT_COBALT, ACCENT_PLUM, ACCENT_TEAL])):
            c = Circle(radius=0.42, stroke_color=col, stroke_width=2.4, fill_color=SURFACE_ELEVATED, fill_opacity=1.0).move_to(tri_center + pt)
            t = Text(f"G{idx+1}", font=FONT_MONO, font_size=22, color=INK_WHITE, weight="BOLD").move_to(c.get_center())
            nodes.add(VGroup(c, t))

        a12 = Arrow(nodes[0].get_center(), nodes[1].get_center(), buff=0.48, color=ACCENT_AMBER, stroke_width=2.6)
        a23 = Arrow(nodes[1].get_center(), nodes[2].get_center(), buff=0.48, color=ACCENT_AMBER, stroke_width=2.6)
        a31 = Arrow(nodes[2].get_center(), nodes[0].get_center(), buff=0.48, color=ACCENT_AMBER, stroke_width=2.6)
        cyc_txt = MathTex(r"G_1 \succ G_2 \succ G_3 \succ G_1", color=ACCENT_AMBER, font_size=32)
        cyc_txt.next_to(nodes, DOWN, buff=0.42)

        clk.play(Write(cyc_mat), FadeIn(cyc_cap), FadeIn(nodes), run_time=1.0)
        clk.play(Create(a12), Create(a23), Create(a31), Write(cyc_txt), run_time=1.4)

        clk.sync_to("s02_07")
        clk.play(Indicate(cyc_txt, color=INK_WHITE), run_time=0.8)
        clk.finish()
        self.play(FadeOut(*self.mobjects), run_time=0.45)


class Scene03RoleMatrix(Scene):
    def construct(self) -> None:
        self.camera.background_color = BG_CHARCOAL
        dur, beats = get_scene_schedule("long_form", "scene03", 70.0)
        clk = SceneClock(self, dur, beats)

        header = make_section_header("02 // FUNCTIONAL ROLE MATRICES", "Specialization and context-driven rank reversal", "RST FORMALIZATION")
        header.to_edge(UP, buff=0.45).to_edge(LEFT, buff=0.85)
        footer = make_citation_footer("Source: RST Sec. 3 (ex:role-aggregation, Seed 202605) · Verified: RoleMatrix.lean")
        footer.to_edge(DOWN, buff=0.38).to_edge(LEFT, buff=0.85)
        clk.play(FadeIn(header), FadeIn(footer), run_time=0.9)

        raw_m = np.array([
            [8.5, 3.0, 2.0, 3.5, 1.0],
            [2.5, 9.0, 1.5, 2.0, 1.5],
            [1.5, 2.0, 8.8, 1.8, 2.0],
            [1.5, 1.8, 1.2, 8.2, 4.5],
        ])
        col_sums = raw_m.sum(axis=0, keepdims=True)
        m_norm = raw_m / col_sums
        row_lbls = ["G1", "G2", "G3", "G4"]
        col_lbls = ["r1 Vis", "r2 Emot", "r3 Prac", "r4 Wknd", "r5 Res"]

        raw_grid, _ = make_role_matrix_table(raw_m, row_lbls, col_lbls, cell_w=1.08, cell_h=0.58, fmt=".1f", highlight_col_max=False)
        raw_grid.to_edge(LEFT, buff=1.15).shift(DOWN * 0.15)
        m_lbl = MathTex(r"M_{4\times 5} \in \mathbb{R}_{\ge 0}^{4\times 5}", font_size=28, color=INK_WHITE)
        m_lbl.next_to(raw_grid, UP, aligned_edge=LEFT, buff=0.28)

        clk.sync_to("s03_02", lead=0.2)
        clk.play(Write(m_lbl), FadeIn(raw_grid, lag_ratio=0.05), run_time=1.8)

        # Beat 3: Column normalization with zero guard
        clk.sync_to("s03_03")
        norm_grid, _ = make_role_matrix_table(m_norm, row_lbls, col_lbls, cell_w=1.08, cell_h=0.58, fmt=".2f", highlight_col_max=True)
        norm_grid.move_to(raw_grid.get_center())
        norm_eq = MathTex(
            r"\tilde{M}_{ij} = \begin{cases} M_{ij} / S_j & S_j > 0 \\ 0 & S_j = 0 \end{cases}",
            font_size=25,
            color=INK_WHITE,
        ).to_edge(RIGHT, buff=0.95).shift(UP * 1.15)
        guard_tag = Text("Zero-column safe · RoleMatrix.lean", font=FONT_MONO, font_size=14, color=ACCENT_VERIFIED)
        guard_tag.next_to(norm_eq, DOWN, aligned_edge=LEFT, buff=0.14)

        clk.play(
            ReplacementTransform(raw_grid, norm_grid),
            ReplacementTransform(m_lbl, MathTex(r"\tilde{M}_{4\times 5}", font_size=28, color=ACCENT_PLUM).move_to(m_lbl)),
            Write(norm_eq),
            FadeIn(guard_tag),
            run_time=1.5,
        )

        # Beat 5–7: Linear scalarization & rank reversal
        clk.sync_to("s03_05")
        agg_eq = MathTex(r"G_i(\boldsymbol{\alpha}) = \sum_{j=1}^{5} \alpha_j \tilde{M}_{ij}", font_size=28, color=INK_WHITE)
        agg_eq.next_to(guard_tag, DOWN, aligned_edge=LEFT, buff=0.35)
        clk.play(Write(agg_eq), run_time=0.9)

        clk.sync_to("s03_06")
        vis_bars, _ = make_weight_bars(["G1", "G2", "G3", "G4"], [0.4167, 0.2225, 0.1716, 0.1893], bar_max_width=3.2, bar_height=0.34, row_buff=0.14)
        vis_title = Text("Visibility weights α_vis  →  G1 Rank #1", font=FONT_MONO, font_size=16, color=ACCENT_COBALT, weight="BOLD")
        vis_panel = VGroup(vis_title, vis_bars).arrange(DOWN, aligned_edge=LEFT, buff=0.16)
        vis_panel.next_to(agg_eq, DOWN, aligned_edge=LEFT, buff=0.32)
        clk.play(FadeIn(vis_panel, shift=UP * 0.12), run_time=1.0)

        clk.sync_to("s03_07")
        sup_bars, _ = make_weight_bars(["G1", "G2", "G3", "G4"], [0.2169, 0.3508, 0.2865, 0.1458], bar_max_width=3.2, bar_height=0.34, row_buff=0.14)
        sup_title = Text("Support weights α_sup  →  G2 Rank #1", font=FONT_MONO, font_size=16, color=ACCENT_PLUM, weight="BOLD")
        sup_panel = VGroup(sup_title, sup_bars).arrange(DOWN, aligned_edge=LEFT, buff=0.16)
        sup_panel.move_to(vis_panel.get_center())
        clk.play(ReplacementTransform(vis_panel, sup_panel), run_time=1.1)

        # Beat 8: Dirichlet sweep (1,000 weightings)
        clk.sync_to("s03_08")
        dir_bars, _ = make_weight_bars(["G1", "G2", "G3", "G4"], [0.227, 0.190, 0.253, 0.330], bar_max_width=3.2, bar_height=0.34, row_buff=0.14, show_rank_badge=False)
        dir_title = Text("1,000 Dirichlet α samples: Top-1 share", font=FONT_MONO, font_size=16, color=ACCENT_TEAL, weight="BOLD")
        dir_panel = VGroup(dir_title, dir_bars).arrange(DOWN, aligned_edge=LEFT, buff=0.16)
        dir_panel.move_to(sup_panel.get_center())
        clk.play(ReplacementTransform(sup_panel, dir_panel), run_time=1.1)

        clk.finish()
        self.play(FadeOut(*self.mobjects), run_time=0.45)


class Scene04Superposition(Scene):
    def construct(self) -> None:
        self.camera.background_color = BG_CHARCOAL
        dur, beats = get_scene_schedule("long_form", "scene04", 64.0)
        clk = SceneClock(self, dur, beats)

        header = make_section_header("03 // RELATIONAL SUPERPOSITION", "Distributed weights vs. shared maxima", "LEAN 4 VERIFIED")
        header.to_edge(UP, buff=0.45).to_edge(LEFT, buff=0.85)
        footer = make_citation_footer("Ref: RST Sec. 3.3 (prop:nobody-first, ex:w99-counterexample) · SharedMaximum.lean")
        footer.to_edge(DOWN, buff=0.38).to_edge(LEFT, buff=0.85)
        clk.play(FadeIn(header), FadeIn(footer), run_time=0.9)

        # Beat 2: State vector lift
        clk.sync_to("s04_02")
        state_eq = MathTex(
            r"|\Psi\rangle = \sum_{i=1}^{n} a_i \bigl(|e_i\rangle \otimes |G_i\rangle\bigr), \qquad w_i = |a_i|^2, \qquad \sum_{i=1}^{n} w_i = 1",
            font_size=31,
            color=INK_WHITE,
        ).shift(UP * 1.35)
        clk.play(Write(state_eq), run_time=1.4)

        clk.sync_to("s04_03")
        scope_box = RoundedRectangle(
            width=11.4, height=0.92, corner_radius=0.08,
            stroke_color=ACCENT_AMBER, stroke_width=1.4, fill_color=SURFACE_DARK, fill_opacity=0.95,
        ).next_to(state_eq, DOWN, buff=0.38)
        scope_txt = Text(
            "SCOPE NOTE: Algebraic generalization for non-commuting context queries — not literal quantum physics or measured phases.",
            font=FONT_SANS, font_size=18, color=ACCENT_AMBER,
        )
        if scope_txt.width > 10.9:
            scope_txt.scale_to_fit_width(10.9)
        scope_txt.move_to(scope_box.get_center())
        clk.play(FadeIn(scope_box), FadeIn(scope_txt), run_time=0.9)

        # Beat 4–5: The (0.99, 0.01) trap
        clk.sync_to("s04_04")
        clk.play(FadeOut(scope_box), FadeOut(scope_txt), state_eq.animate.scale(0.84).to_edge(LEFT, buff=0.9).shift(UP * 0.15), run_time=0.8)

        trap_q = Text("Model A (DistributedWeights):  ∃ i ≠ j,  w_i > 0  ∧  w_j > 0   ⇒   ∀ k, w_k < 1", font=FONT_MONO, font_size=17, color=INK_MUTED)
        trap_q.next_to(state_eq, DOWN, aligned_edge=LEFT, buff=0.32)
        trap_claim = Text("False leap:  \"Therefore nobody is first!\"", font=FONT_SANS, font_size=22, color=ACCENT_CRIMSON, weight="BOLD")
        trap_claim.next_to(trap_q, DOWN, aligned_edge=LEFT, buff=0.18)
        clk.play(FadeIn(trap_q), FadeIn(trap_claim), run_time=1.0)

        clk.sync_to("s04_05")
        w99_tex = MathTex(r"\mathbf{w}_{99} = (0.99,\; 0.01)", font_size=36, color=ACCENT_COBALT)
        w99_tex.next_to(trap_claim, DOWN, aligned_edge=LEFT, buff=0.34)
        w99_bars, w99_rows = make_weight_bars(["G1", "G2"], [0.99, 0.01], colors=[ACCENT_COBALT, ACCENT_AMBER], bar_max_width=4.8, bar_height=0.44, row_buff=0.22)
        w99_bars.next_to(w99_tex, DOWN, aligned_edge=LEFT, buff=0.26)

        rank_def = MathTex(r"r_i(\mathbf{w}) = 1 + \#\{j : w_j > w_i\}", font_size=28, color=INK_WHITE)
        rank_def.to_edge(RIGHT, buff=1.1).shift(DOWN * 0.2)
        verdict = Text("Both w_k < 1, yet G1 is still Rank #1.", font=FONT_SANS, font_size=21, color=ACCENT_VERIFIED, weight="BOLD")
        verdict.next_to(rank_def, DOWN, aligned_edge=LEFT, buff=0.25)

        clk.play(Write(w99_tex), FadeIn(w99_bars), Write(rank_def), run_time=1.2)
        clk.play(FadeIn(verdict), Indicate(w99_rows[0][-1], color=ACCENT_VERIFIED), run_time=0.9)

        # Beat 6: SharedMaximum contrast
        clk.sync_to("s04_06")
        shared_bars, _ = make_weight_bars(["G1", "G2", "G3"], [0.45, 0.45, 0.10], bar_max_width=4.4, bar_height=0.38, row_buff=0.18)
        shared_bars.move_to(w99_bars.get_center() + DOWN * 0.15)
        shared_lbl = Text("Model B (SharedMaximum):  r_1 = r_2 = 1", font=FONT_MONO, font_size=18, color=ACCENT_PLUM, weight="BOLD")
        shared_lbl.next_to(shared_bars, UP, aligned_edge=LEFT, buff=0.18)
        clk.play(
            FadeOut(w99_tex), FadeOut(w99_bars), FadeOut(verdict),
            FadeIn(shared_lbl), FadeIn(shared_bars),
            run_time=1.0,
        )

        clk.finish()
        self.play(FadeOut(*self.mobjects), run_time=0.45)
