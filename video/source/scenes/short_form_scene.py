"""Vertical 9:16 short-form adaptation (~60s): The (0.99, 0.01) Trap & Uncertainty Hook."""

from __future__ import annotations

import numpy as np
from manim import (
    DOWN,
    FadeIn,
    FadeOut,
    Indicate,
    LEFT,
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
    config,
)

from source.components.editorial import make_end_card, make_epistemic_badge
from source.components.math_viz import (
    make_operator_basis_diagram,
    make_role_matrix_table,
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
    INK_MUTED,
    INK_WHITE,
    SURFACE_DARK,
)
from source.scenes.timing import SceneClock, get_scene_schedule


class ShortFormHookScene(Scene):
    def setup(self) -> None:
        config.frame_width = 9.0
        config.frame_height = 16.0
        config.pixel_width = 1080
        config.pixel_height = 1920
        config.frame_rate = 30

    def construct(self) -> None:
        self.camera.background_color = BG_CHARCOAL
        dur, beats = get_scene_schedule("short_form", "sf01", 60.0)
        # Short-form uses single continuous scene spanning sf01..sf04
        from source.scenes.timing import load_timing_manifest
        sf_data = load_timing_manifest().get("short_form", {})
        if sf_data:
            total_dur = float(sf_data["total_duration"])
            all_beats = {b["beat"]: float(b["start"]) for b in sf_data.get("beats", [])}
        else:
            total_dur = 60.0
            all_beats = {}
        clk = SceneClock(self, total_dur, all_beats)

        # BEAT 1 (0–5s): Immediate Hook
        hook_kicker = make_epistemic_badge("RELATIONAL SUPERPOSITION THEORY")
        hook_title = Text(
            "More than one\nperson ≠\nNobody is first.",
            font=FONT_SERIF,
            font_size=56,
            color=INK_WHITE,
            weight="BOLD",
            line_spacing=1.15,
        )
        hook_stack = VGroup(hook_kicker, hook_title).arrange(DOWN, buff=0.45).shift(UP * 1.4)
        clk.play(FadeIn(hook_kicker), FadeIn(hook_title, shift=UP * 0.2), run_time=0.8)

        # BEAT 2: The (0.99, 0.01) Trap
        clk.sync_to("sf_02")
        trap_sub = Text(
            "If everyone's weight is < 1,\nis there no rank #1?",
            font=FONT_SANS,
            font_size=30,
            color=INK_MUTED,
            line_spacing=1.25,
        ).next_to(hook_stack, DOWN, buff=0.7)
        clk.play(FadeIn(trap_sub), run_time=0.9)

        clk.sync_to("sf_03")
        clk.play(FadeOut(hook_stack), FadeOut(trap_sub), run_time=0.5)

        w99_badge = make_epistemic_badge("LEAN 4 COUNTEREXAMPLE")
        w99_eq = MathTex(r"\mathbf{w}_{99} = (0.99,\; 0.01)", font_size=52, color=ACCENT_COBALT)
        w99_bars, w99_rows = make_weight_bars(
            ["G1", "G2"], [0.99, 0.01],
            colors=[ACCENT_COBALT, ACCENT_AMBER],
            bar_max_width=4.6, bar_height=0.58, row_buff=0.35,
        )
        w99_checks = Text("0.99 < 1   and   0.01 < 1   ⇒   G1 is STILL Rank #1", font=FONT_MONO, font_size=21, color=ACCENT_VERIFIED, weight="BOLD")
        if w99_checks.width > 7.4:
            w99_checks.scale_to_fit_width(7.4)

        b2_group = VGroup(w99_badge, w99_eq, w99_bars, w99_checks).arrange(DOWN, buff=0.52).shift(UP * 0.9)
        clk.play(FadeIn(w99_badge), Write(w99_eq), FadeIn(w99_bars), run_time=1.3)
        clk.play(FadeIn(w99_checks), Indicate(w99_rows[0][-1], color=ACCENT_VERIFIED), run_time=1.0)

        # BEAT 3: SharedMaximum & Role Switching
        clk.sync_to("sf_04")
        clk.play(FadeOut(b2_group), run_time=0.45)

        b3_hdr = Text("When nobody actually IS first:", font=FONT_SERIF, font_size=38, color=INK_WHITE, weight="BOLD")
        tie_lbl = Text("1. SharedMaximum tie", font=FONT_MONO, font_size=24, color=ACCENT_PLUM, weight="BOLD")
        tie_bars, _ = make_weight_bars(["G1", "G2", "G3"], [0.45, 0.45, 0.10], bar_max_width=4.3, bar_height=0.44, row_buff=0.20)
        flip_lbl = Text("2. Context flips role leaders", font=FONT_MONO, font_size=24, color=ACCENT_TEAL, weight="BOLD")
        mini_m, _ = make_role_matrix_table(
            np.array([[0.61, 0.19], [0.18, 0.57]]),
            ["G1", "G2"], ["r1 Vis", "r2 Emot"],
            cell_w=1.45, cell_h=0.68, fmt=".2f", highlight_col_max=True,
        )
        b3_stack = VGroup(b3_hdr, tie_lbl, tie_bars, flip_lbl, mini_m).arrange(DOWN, buff=0.38).shift(UP * 0.75)
        if b3_stack.width > 7.6:
            b3_stack.scale_to_fit_width(7.6)
        clk.play(FadeIn(b3_stack, lag_ratio=0.12), run_time=1.8)

        # BEAT 4: Uncertainty Bridge & CTA
        clk.sync_to("sf_05")
        clk.play(FadeOut(b3_stack), run_time=0.45)

        rot_diag = make_operator_basis_diagram(gamma_deg=38.0, radius=1.55)
        rob_eq = MathTex(r"\Delta R \cdot \Delta L \;\ge\; \frac{1}{2}\bigl|\langle[\hat{R}, \hat{L}]\rangle\bigr|", font_size=44, color=INK_WHITE)
        rob_note = Text("Robertson (1929) Uncertainty Relation", font=FONT_MONO, font_size=20, color=ACCENT_COBALT)
        b4_stack = VGroup(rot_diag, rob_eq, rob_note).arrange(DOWN, buff=0.45).shift(UP * 0.95)
        clk.play(FadeIn(rot_diag), Write(rob_eq), FadeIn(rob_note), run_time=1.5)

        clk.sync_to("sf_06")
        clk.play(FadeOut(b4_stack), run_time=0.45)
        cta_box = RoundedRectangle(width=7.4, height=4.4, corner_radius=0.14, stroke_color=ACCENT_COBALT, stroke_width=2.0, fill_color=SURFACE_DARK, fill_opacity=0.96)
        cta_kicker = Text("FULL 8-MINUTE DOCUMENTARY", font=FONT_MONO, font_size=22, color=ACCENT_AMBER, weight="BOLD")
        cta_title = Text("The Mathematics of Not Being\nSomeone's First Choice", font=FONT_SERIF, font_size=38, color=INK_WHITE, weight="BOLD", line_spacing=1.2)
        cta_sub = Text("Role Matrices · Robertson Bounds · Poke Rule · Lean 4 Proofs", font=FONT_SANS, font_size=21, color=INK_MUTED)
        if cta_sub.width > 6.8:
            cta_sub.scale_to_fit_width(6.8)
        cta_inner = VGroup(cta_kicker, cta_title, cta_sub).arrange(DOWN, buff=0.35).move_to(cta_box.get_center())
        cta = VGroup(cta_box, cta_inner).shift(UP * 0.85)
        clk.play(FadeIn(cta, scale=0.96), run_time=1.0)
        clk.finish()
