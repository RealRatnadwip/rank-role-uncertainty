"""Vertical 9:16 short-form explainer (~58s): situationship role partitioning, the poke pause, and rst.745482.xyz."""

from __future__ import annotations

import numpy as np
from manim import (
    Circle,
    DOWN,
    FadeIn,
    FadeOut,
    Group,
    ImageMobject,
    Indicate,
    LaggedStart,
    LEFT,
    Line,
    ORIGIN,
    ReplacementTransform,
    RIGHT,
    RoundedRectangle,
    Scene,
    Text,
    UP,
    VGroup,
    config,
)

from source.components.editorial import make_chat_bubble_card
from source.components.math_viz import make_role_matrix_table
from source.configuration.design_system import (
    ACCENT_AMBER,
    ACCENT_COBALT,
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
from source.scenes.timing import SceneClock, load_timing_manifest


class ShortFormHookScene(Scene):
    def setup(self) -> None:
        config.frame_width = 9.0
        config.frame_height = 16.0
        config.pixel_width = 1080
        config.pixel_height = 1920
        config.frame_rate = 30

    def construct(self) -> None:
        self.camera.background_color = BG_CHARCOAL
        sf_data = load_timing_manifest().get("short_form", {})
        total_dur = float(sf_data.get("total_duration", 58.0))
        all_beats = {b["beat"]: float(b["start"]) for b in sf_data.get("beats", [])}
        clk = SceneClock(self, total_dur, all_beats)

        # Keep visual block clear of right 160px mobile rail and bottom 340px UI
        safe_w = 6.85
        x_shift = LEFT * 0.22

        # BEAT 1 (Frame 0 composed — no fade from black): Coffee-table photo + situationship hook
        bg_photo_path = IMAGES_DIR / "cafe_table_coffee.jpg"
        backdrop = Group()
        if bg_photo_path.exists():
            bg_img = ImageMobject(str(bg_photo_path))
            bg_img.scale_to_fit_height(16.2).move_to(ORIGIN)
            scrim = RoundedRectangle(
                width=9.2, height=16.2, corner_radius=0,
                stroke_width=0, fill_color=BG_CHARCOAL, fill_opacity=0.80,
            )
            backdrop.add(bg_img, scrim)
            self.add(bg_img, scrim)

        hook_title = Text(
            "Maybe they aren't\nhiding the list.",
            font=FONT_SERIF, font_size=54, color=INK_WHITE, weight="BOLD", line_spacing=1.14,
        )
        chat_card = make_chat_bubble_card("so what are we?", timestamp="02:14", show_typing=True, width=6.2)
        b1_group = VGroup(hook_title, chat_card).arrange(DOWN, buff=0.65).shift(UP * 1.8 + x_shift)
        if b1_group.width > safe_w:
            b1_group.scale_to_fit_width(safe_w)
        self.add(b1_group)

        clk.sync_to("sf_02", lead=0.2)
        no_list = Text("What if the list doesn't exist?", font=FONT_MONO, font_size=23, color=ACCENT_AMBER, weight="BOLD")
        no_list.next_to(b1_group, DOWN, buff=0.55)
        clk.play(FadeIn(no_list, shift=UP * 0.12), run_time=0.7)

        # BEAT 2: Four situationship role jobs
        clk.sync_to("sf_03", lead=0.4)
        clk.play(FadeOut(b1_group), FadeOut(no_list), run_time=0.4)

        jobs_hdr = Text("Instead of a ranking, there are jobs:", font=FONT_SERIF, font_size=34, color=INK_WHITE, weight="BOLD")
        jobs_spec = [
            ("G1", "Weekend photos", "Public visibility", ACCENT_COBALT),
            ("G2", "2:00 a.m. voice notes", "When things go wrong", ACCENT_PLUM),
            ("G3", "Dinner & logistics", "When life gets tight", ACCENT_TEAL),
            ("G4", "3-week check-ins", "Keeps the thread alive", ACCENT_AMBER),
        ]
        job_cards = VGroup()
        for gid, main_s, sub_s, col in jobs_spec:
            box = RoundedRectangle(
                width=6.5, height=1.22, corner_radius=0.12,
                stroke_color=col, stroke_width=1.8, fill_color=SURFACE_DARK, fill_opacity=0.95,
            )
            tag = Text(gid, font=FONT_MONO, font_size=24, color=col, weight="BOLD")
            t_main = Text(main_s, font=FONT_SANS, font_size=24, color=INK_WHITE, weight="BOLD")
            t_sub = Text(sub_s, font=FONT_MONO, font_size=16, color=INK_MUTED)
            tag.align_to(box, LEFT).shift(RIGHT * 0.30)
            t_main.next_to(tag, RIGHT, buff=0.35).shift(UP * 0.16)
            t_sub.next_to(t_main, DOWN, aligned_edge=LEFT, buff=0.06)
            job_cards.add(VGroup(box, tag, t_main, t_sub))
        job_cards.arrange(DOWN, buff=0.22)
        b2_stack = VGroup(jobs_hdr, job_cards).arrange(DOWN, buff=0.45).shift(UP * 1.45 + x_shift)
        if b2_stack.width > safe_w:
            b2_stack.scale_to_fit_width(safe_w)

        clk.play(FadeIn(jobs_hdr), LaggedStart(*[FadeIn(c, shift=RIGHT * 0.18) for c in job_cards[:2]], lag_ratio=0.25), run_time=1.3)
        clk.sync_to("sf_04", lead=0.3)
        clk.play(LaggedStart(*[FadeIn(c, shift=RIGHT * 0.18) for c in job_cards[2:]], lag_ratio=0.25), run_time=1.2)

        # BEAT 3: Why nobody is #1 (disjoint role peaks + day flip)
        clk.sync_to("sf_05", lead=0.4)
        if len(backdrop) > 0:
            clk.play(FadeOut(b2_stack), FadeOut(backdrop), run_time=0.45)
        else:
            clk.play(FadeOut(b2_stack), run_time=0.45)

        m_vals = np.array([
            [0.61, 0.19, 0.15, 0.23],
            [0.18, 0.57, 0.11, 0.13],
            [0.11, 0.13, 0.65, 0.12],
            [0.11, 0.11, 0.09, 0.53],
        ])
        mat_grid, _ = make_role_matrix_table(
            m_vals, ["G1", "G2", "G3", "G4"], ["Wknd", "2am", "Prac", "Res"],
            cell_w=1.18, cell_h=0.68, fmt=".2f", highlight_col_max=True,
        )
        ctx_sat = self._ctx_pill("SATURDAY NIGHT  →  G1 IS #1", ACCENT_COBALT)
        ctx_2am = self._ctx_pill("TUESDAY 2:00 A.M.  →  G2 IS #1", ACCENT_PLUM)
        b3_hdr = Text("Nobody is doing the whole job.", font=FONT_SERIF, font_size=36, color=INK_WHITE, weight="BOLD")
        b3_stack = VGroup(b3_hdr, mat_grid, ctx_sat).arrange(DOWN, buff=0.52).shift(UP * 1.55 + x_shift)
        if b3_stack.width > safe_w:
            b3_stack.scale_to_fit_width(safe_w)
        ctx_2am.move_to(ctx_sat.get_center()).scale_to_fit_width(ctx_sat.width)

        clk.play(FadeIn(b3_hdr), FadeIn(mat_grid, lag_ratio=0.05), FadeIn(ctx_sat), run_time=1.6)
        clk.wait(2.4)
        clk.play(ReplacementTransform(ctx_sat, ctx_2am), run_time=0.75)

        # BEAT 4: The Poke & 55-page monograph + rst.745482.xyz
        clk.sync_to("sf_06", lead=0.4)
        clk.play(FadeOut(b3_hdr), FadeOut(mat_grid), FadeOut(ctx_2am), run_time=0.4)

        poke_card = make_chat_bubble_card("so what are we?", timestamp="02:14", show_typing=True, width=6.2)
        break_txt = Text(
            "Forcing a ranking onto roles\nbreaks the arrangement.",
            font=FONT_SERIF, font_size=40, color=INK_WHITE, weight="BOLD", line_spacing=1.18,
        )
        b4_top = VGroup(poke_card, break_txt).arrange(DOWN, buff=0.55).shift(UP * 1.7 + x_shift)
        if b4_top.width > safe_w:
            b4_top.scale_to_fit_width(safe_w)
        clk.play(FadeIn(b4_top, scale=0.97), run_time=0.9)
        clk.play(Indicate(poke_card[5], color=ACCENT_AMBER), run_time=0.8)

        clk.sync_to("sf_07", lead=0.4)
        clk.play(FadeOut(b4_top), run_time=0.4)

        end_box = RoundedRectangle(
            width=safe_w, height=5.1, corner_radius=0.16,
            stroke_color=ACCENT_COBALT, stroke_width=2.0, fill_color=SURFACE_DARK, fill_opacity=0.97,
        )
        e_kicker = Text("55 PAGES  ·  LEAN 4 FORMAL PROOFS", font=FONT_MONO, font_size=20, color=ACCENT_VERIFIED, weight="BOLD")
        e_title = Text(
            "The Rank-Role\nUncertainty Principle",
            font=FONT_SERIF, font_size=48, color=INK_WHITE, weight="BOLD", line_spacing=1.14,
        )
        e_rule = Line(LEFT * 2.0, RIGHT * 2.0, stroke_color=ACCENT_COBALT, stroke_width=2.0)
        e_sub = Text("Full 8-minute breakdown on the channel", font=FONT_SANS, font_size=24, color=INK_MUTED)
        e_url = Text("rst.745482.xyz", font=FONT_MONO, font_size=30, color=ACCENT_TEAL, weight="BOLD")
        e_inner = VGroup(e_kicker, e_title, e_rule, e_sub, e_url).arrange(DOWN, buff=0.32)
        if e_inner.width > safe_w - 0.6:
            e_inner.scale_to_fit_width(safe_w - 0.6)
        e_inner.move_to(end_box.get_center())
        end_card = VGroup(end_box, e_inner).shift(UP * 1.45 + x_shift)
        clk.play(FadeIn(end_card, scale=0.96), run_time=0.9)
        clk.finish()

    @staticmethod
    def _ctx_pill(label: str, color: str) -> VGroup:
        t = Text(label, font=FONT_MONO, font_size=20, color=color, weight="BOLD")
        box = RoundedRectangle(
            width=t.width + 0.65, height=t.height + 0.36, corner_radius=0.10,
            stroke_color=color, stroke_width=1.6, fill_color=SURFACE_ELEVATED, fill_opacity=0.95,
        )
        t.move_to(box.get_center())
        return VGroup(box, t)
