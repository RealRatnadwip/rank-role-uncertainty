"""Editorial layout components: epistemic badges, framed photo plates, chat bubbles, and end cards."""

from __future__ import annotations

from pathlib import Path
from manim import (
    DOWN,
    LEFT,
    ORIGIN,
    RIGHT,
    UP,
    Circle,
    FadeIn,
    Group,
    ImageMobject,
    Line,
    RoundedRectangle,
    Text,
    VGroup,
    VMobject,
)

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
    INK_DIM,
    INK_MUTED,
    INK_WHITE,
    SURFACE_DARK,
    SURFACE_ELEVATED,
)

EPISTEMIC_COLORS = {
    "ESTABLISHED MATH": ACCENT_COBALT,
    "RST FORMALIZATION": ACCENT_PLUM,
    "BEHAVIORAL ASSUMPTION": ACCENT_AMBER,
    "EMPIRICAL HYPOTHESIS": ACCENT_AMBER,
    "SYNTHETIC SIMULATION": ACCENT_TEAL,
    "LEAN 4 VERIFIED": ACCENT_VERIFIED,
}


def make_epistemic_badge(label: str, font_size: int = 16) -> VGroup:
    """Create a crisp editorial epistemic tag pill."""
    key = label.upper()
    accent = EPISTEMIC_COLORS.get(key, ACCENT_COBALT)
    txt = Text(key, font=FONT_MONO, font_size=font_size, color=accent, weight="MEDIUM")
    pad_x = 0.24
    pad_y = 0.12
    box = RoundedRectangle(
        width=txt.width + pad_x * 2,
        height=txt.height + pad_y * 2,
        corner_radius=0.06,
        stroke_color=accent,
        stroke_width=1.4,
        fill_color=SURFACE_DARK,
        fill_opacity=0.92,
    )
    txt.move_to(box.get_center())
    return VGroup(box, txt)


def make_section_header(
    index_label: str,
    title: str,
    badge_label: str | None = None,
    max_width: float = 12.2,
    title_size: int = 34,
) -> VGroup:
    """Create a clean top-aligned section header with optional epistemic pill."""
    idx_txt = Text(index_label.upper(), font=FONT_MONO, font_size=16, color=INK_MUTED)
    title_txt = Text(title, font=FONT_SERIF, font_size=title_size, color=INK_WHITE, weight="BOLD")
    if title_txt.width > max_width:
        title_txt.scale_to_fit_width(max_width)
    title_txt.next_to(idx_txt, DOWN, aligned_edge=LEFT, buff=0.08)
    rule = Line(
        LEFT * 0.0,
        RIGHT * min(max_width, max(title_txt.width, 4.5)),
        stroke_color=BORDER_HAIRLINE,
        stroke_width=1.2,
    ).next_to(title_txt, DOWN, aligned_edge=LEFT, buff=0.14)
    header = VGroup(idx_txt, title_txt, rule)
    if badge_label:
        badge = make_epistemic_badge(badge_label)
        badge.next_to(idx_txt, RIGHT, buff=0.28)
        badge.align_to(idx_txt, ORIGIN)
        header.add(badge)
    return header


def make_citation_footer(text: str, font_size: int = 15) -> Text:
    """Muted source/reference line for mathematical attribution."""
    return Text(text, font=FONT_MONO, font_size=font_size, color=INK_DIM)


def make_framed_photo(
    image_path: Path,
    target_width: float = 4.2,
    caption: str | None = None,
    subcaption: str | None = None,
) -> Group:
    """Wrap a stock or archival photograph in a dark archival frame with corner crop marks."""
    img = ImageMobject(str(image_path))
    img.scale_to_fit_width(target_width)

    border = RoundedRectangle(
        width=img.width + 0.16,
        height=img.height + 0.16,
        corner_radius=0.04,
        stroke_color=BORDER_HAIRLINE,
        stroke_width=1.4,
        fill_color=SURFACE_DARK,
        fill_opacity=1.0,
    )
    img.move_to(border.get_center())

    # Subtle editorial corner crop marks
    mk = 0.16
    tl = border.get_corner([-1, 1, 0])
    tr = border.get_corner([1, 1, 0])
    bl = border.get_corner([-1, -1, 0])
    br = border.get_corner([1, -1, 0])
    crops = VGroup(
        Line(tl, tl + RIGHT * mk, color=INK_MUTED, stroke_width=1.6),
        Line(tl, tl + DOWN * mk, color=INK_MUTED, stroke_width=1.6),
        Line(tr, tr + LEFT * mk, color=INK_MUTED, stroke_width=1.6),
        Line(tr, tr + DOWN * mk, color=INK_MUTED, stroke_width=1.6),
        Line(bl, bl + RIGHT * mk, color=INK_MUTED, stroke_width=1.6),
        Line(bl, bl + [0, mk, 0], color=INK_MUTED, stroke_width=1.6),
        Line(br, br + LEFT * mk, color=INK_MUTED, stroke_width=1.6),
        Line(br, br + [0, mk, 0], color=INK_MUTED, stroke_width=1.6),
    )

    items: list = [border, img, crops]
    if caption:
        cap = Text(caption, font=FONT_SANS, font_size=18, color=INK_WHITE, weight="MEDIUM")
        cap.next_to(border, DOWN, buff=0.14)
        items.append(cap)
        if subcaption:
            sub = Text(subcaption, font=FONT_MONO, font_size=14, color=INK_MUTED)
            sub.next_to(cap, DOWN, buff=0.06)
            items.append(sub)
    return Group(*items)


def make_chat_bubble_card(
    prompt_text: str = "So what are we?",
    timestamp: str = "23:41",
    show_typing: bool = True,
    width: float = 5.4,
) -> VGroup:
    """Minimalist dark message thread card showing the 'poke' question and silence latency."""
    card = RoundedRectangle(
        width=width,
        height=2.2 if show_typing else 1.45,
        corner_radius=0.14,
        stroke_color=BORDER_HAIRLINE,
        stroke_width=1.5,
        fill_color=SURFACE_DARK,
        fill_opacity=0.96,
    )
    msg_box = RoundedRectangle(
        width=width - 0.8,
        height=0.72,
        corner_radius=0.12,
        stroke_color=ACCENT_PLUM,
        stroke_width=1.4,
        fill_color=SURFACE_ELEVATED,
        fill_opacity=1.0,
    ).move_to(card.get_top() + DOWN * 0.56)
    msg_txt = Text(f'"{prompt_text}"', font=FONT_SANS, font_size=22, color=INK_WHITE)
    msg_txt.move_to(msg_box.get_center() + LEFT * 0.25)
    ts_txt = Text(timestamp, font=FONT_MONO, font_size=13, color=INK_DIM)
    ts_txt.next_to(msg_box.get_right(), LEFT, buff=0.16).shift(DOWN * 0.14)

    group = VGroup(card, msg_box, msg_txt, ts_txt)
    if show_typing:
        typing_pill = RoundedRectangle(
            width=1.35,
            height=0.50,
            corner_radius=0.22,
            stroke_color=BORDER_HAIRLINE,
            stroke_width=1.2,
            fill_color=BG_CHARCOAL,
            fill_opacity=1.0,
        ).next_to(msg_box, DOWN, aligned_edge=LEFT, buff=0.22)
        dots = VGroup(*[
            Circle(radius=0.055, fill_color=INK_MUTED, fill_opacity=0.85, stroke_width=0)
            for _ in range(3)
        ]).arrange(RIGHT, buff=0.14).move_to(typing_pill.get_center())
        latency_lbl = Text("silence phase  tau_s", font=FONT_MONO, font_size=14, color=ACCENT_AMBER)
        latency_lbl.next_to(typing_pill, RIGHT, buff=0.22)
        group.add(typing_pill, dots, latency_lbl)
    return group


def make_end_card(is_vertical: bool = False) -> VGroup:
    """Final editorial title card matching the RST v1.2 monograph identity."""
    kicker = Text(
        "RELATIONAL SUPERPOSITION THEORY  //  v1.2",
        font=FONT_MONO,
        font_size=18 if not is_vertical else 22,
        color=INK_MUTED,
    )
    title = Text(
        "The Rank-Role\nUncertainty Principle" if is_vertical else "The Rank-Role Uncertainty Principle",
        font=FONT_SERIF,
        font_size=48 if not is_vertical else 52,
        color=INK_WHITE,
        weight="BOLD",
        line_spacing=1.15,
    )
    rule = Line(LEFT * 2.8, RIGHT * 2.8, stroke_color=ACCENT_COBALT, stroke_width=2.0)
    sub = Text(
        "Monograph (55 pp.)  ·  Lean 4 Formal Proofs (20 modules, 0 sorry)  ·  Deterministic Simulations",
        font=FONT_SANS,
        font_size=18 if not is_vertical else 20,
        color=INK_MUTED,
    )
    if is_vertical and sub.width > 7.4:
        sub.scale_to_fit_width(7.4)
    repo = Text(
        "github.com/RealRatnadwip/rank-role-uncertainty  ·  rst.745482.xyz",
        font=FONT_MONO,
        font_size=16 if not is_vertical else 18,
        color=ACCENT_TEAL,
    )
    stack = VGroup(kicker, title, rule, sub, repo).arrange(DOWN, buff=0.34)
    return stack

