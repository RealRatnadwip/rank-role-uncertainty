"""Reusable mathematical visualization components: role matrices, weight bars, operators, and graphs."""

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
    Line,
    MathTex,
    Rectangle,
    RoundedRectangle,
    Text,
    VGroup,
)

from source.configuration.design_system import (
    ACCENT_AMBER,
    ACCENT_COBALT,
    ACCENT_PLUM,
    ACCENT_TEAL,
    BORDER_HAIRLINE,
    FONT_MONO,
    FONT_SANS,
    INK_DIM,
    INK_MUTED,
    INK_WHITE,
    PARTNER_COLORS,
    SURFACE_DARK,
    SURFACE_ELEVATED,
)


def make_weight_bars(
    labels: list[str],
    weights: list[float],
    colors: list[str] | None = None,
    bar_max_width: float = 4.6,
    bar_height: float = 0.40,
    row_buff: float = 0.22,
    show_rank_badge: bool = True,
) -> tuple[VGroup, list[VGroup]]:
    """Build horizontal proportional weight bars with exact competition ordinal ranks."""
    colors = colors or PARTNER_COLORS
    arr = np.asarray(weights, dtype=float)
    ranks = [1 + int(np.sum(arr > arr[i] + 1e-9)) for i in range(len(arr))]

    rows_vg = VGroup()
    row_refs: list[VGroup] = []
    for i, (lbl, w) in enumerate(zip(labels, weights)):
        c = colors[i % len(colors)]
        name_txt = Text(lbl, font=FONT_MONO, font_size=20, color=INK_WHITE, weight="MEDIUM")
        track = RoundedRectangle(
            width=bar_max_width,
            height=bar_height,
            corner_radius=0.06,
            stroke_color=BORDER_HAIRLINE,
            stroke_width=1.0,
            fill_color=SURFACE_DARK,
            fill_opacity=1.0,
        )
        fill_w = max(0.05, bar_max_width * float(np.clip(w, 0.0, 1.0)))
        fill = RoundedRectangle(
            width=fill_w,
            height=bar_height - 0.04,
            corner_radius=0.05,
            stroke_width=0,
            fill_color=c,
            fill_opacity=0.92 if w > 0 else 0.15,
        )
        fill.align_to(track, LEFT).shift(RIGHT * 0.02)
        val_txt = Text(f"{w:.2f}", font=FONT_MONO, font_size=19, color=INK_WHITE)
        name_txt.next_to(track, LEFT, buff=0.22)
        val_txt.next_to(track, RIGHT, buff=0.20)

        row = VGroup(name_txt, track, fill, val_txt)
        if show_rank_badge:
            r = ranks[i]
            badge_col = ACCENT_COBALT if r == 1 else INK_DIM
            r_txt = Text(f"#{r}", font=FONT_MONO, font_size=17, color=badge_col, weight="BOLD" if r == 1 else "NORMAL")
            r_txt.next_to(val_txt, RIGHT, buff=0.22)
            row.add(r_txt)
        rows_vg.add(row)
        row_refs.append(row)

    rows_vg.arrange(DOWN, aligned_edge=LEFT, buff=row_buff)
    return rows_vg, row_refs


def make_role_matrix_table(
    matrix: np.ndarray,
    row_labels: list[str],
    col_labels: list[str],
    cell_w: float = 1.12,
    cell_h: float = 0.62,
    fmt: str = ".1f",
    highlight_col_max: bool = False,
) -> tuple[VGroup, list[list[VGroup]]]:
    """Build a crisp numeric matrix grid with optional per-column leader highlights."""
    n_rows, n_cols = matrix.shape
    col_max_idx = [int(np.argmax(matrix[:, j])) for j in range(n_cols)]

    grid = VGroup()
    cells: list[list[VGroup]] = []

    # Column headers
    col_hdrs = VGroup()
    for j, cl in enumerate(col_labels):
        t = Text(cl, font=FONT_MONO, font_size=16, color=INK_MUTED)
        t.move_to([j * (cell_w + 0.08), 0.56, 0])
        col_hdrs.add(t)
    grid.add(col_hdrs)

    for i in range(n_rows):
        row_cells: list[VGroup] = []
        r_lbl = Text(row_labels[i], font=FONT_MONO, font_size=18, color=PARTNER_COLORS[i % len(PARTNER_COLORS)], weight="BOLD")
        r_lbl.move_to([-0.92, -i * (cell_h + 0.08), 0])
        grid.add(r_lbl)

        for j in range(n_cols):
            val = float(matrix[i, j])
            is_leader = highlight_col_max and (col_max_idx[j] == i)
            col_accent = PARTNER_COLORS[i % len(PARTNER_COLORS)]
            bg = RoundedRectangle(
                width=cell_w,
                height=cell_h,
                corner_radius=0.05,
                stroke_color=col_accent if is_leader else BORDER_HAIRLINE,
                stroke_width=2.0 if is_leader else 1.0,
                fill_color=SURFACE_ELEVATED if is_leader else SURFACE_DARK,
                fill_opacity=0.95,
            )
            bg.move_to([j * (cell_w + 0.08), -i * (cell_h + 0.08), 0])
            num = Text(f"{val:{fmt}}", font=FONT_MONO, font_size=18, color=INK_WHITE if is_leader else INK_MUTED, weight="BOLD" if is_leader else "NORMAL")
            num.move_to(bg.get_center())
            cell_vg = VGroup(bg, num)
            grid.add(cell_vg)
            row_cells.append(cell_vg)
        cells.append(row_cells)

    grid.move_to(ORIGIN)
    return grid, cells


def make_operator_basis_diagram(gamma_deg: float = 0.0, radius: float = 1.65, psi_label: str = r"|\Psi_2\rangle") -> VGroup:
    """Create a 2D geometric diagram comparing fixed rank basis R against rotated role basis L(gamma)."""
    circ = Circle(radius=radius, stroke_color=BORDER_HAIRLINE, stroke_width=1.4)
    r_x = Arrow(ORIGIN, RIGHT * radius * 1.15, buff=0, stroke_width=2.5, color=ACCENT_COBALT, max_tip_length_to_length_ratio=0.14)
    r_y = Arrow(ORIGIN, UP * radius * 1.15, buff=0, stroke_width=2.5, color=ACCENT_COBALT, max_tip_length_to_length_ratio=0.14)
    lbl_r = MathTex(r"\hat{R}\text{ basis}", color=ACCENT_COBALT, font_size=26).next_to(r_x, RIGHT, buff=0.10)

    theta = np.deg2rad(gamma_deg)
    u1 = np.array([np.cos(theta), np.sin(theta), 0.0]) * radius * 1.10
    u2 = np.array([-np.sin(theta), np.cos(theta), 0.0]) * radius * 1.10
    l_x = Arrow(ORIGIN, u1, buff=0, stroke_width=2.5, color=ACCENT_PLUM, max_tip_length_to_length_ratio=0.14)
    l_y = Arrow(ORIGIN, u2, buff=0, stroke_width=2.5, color=ACCENT_PLUM, max_tip_length_to_length_ratio=0.14)
    lbl_l = MathTex(r"\hat{L}(\gamma)", color=ACCENT_PLUM, font_size=26).next_to(l_x.get_end(), UP + RIGHT * 0.4, buff=0.08)

    # Example state vector psi in the first quadrant
    psi_dir = np.array([3.0 / 5.0, 4.0 / 5.0, 0.0]) * radius * 0.96
    psi_vec = Arrow(ORIGIN, psi_dir, buff=0, stroke_width=3.2, color=INK_WHITE, max_tip_length_to_length_ratio=0.14)
    lbl_psi = MathTex(psi_label, color=INK_WHITE, font_size=26).next_to(psi_vec.get_end(), UP, buff=0.10)

    return VGroup(circ, r_x, r_y, lbl_r, l_x, l_y, lbl_l, psi_vec, lbl_psi)


def make_social_graph(
    n: int = 8,
    edges: list[tuple[int, int]] | None = None,
    poked_node: int = 0,
    informed_nodes: set[int] | None = None,
    radius: float = 1.85,
) -> tuple[VGroup, list[VGroup], dict[tuple[int, int], Line]]:
    """Build an n-node friend overlap graph G_soc with optional exposed cluster styling."""
    informed = informed_nodes or set()
    if edges is None:
        edges = [(0, 1), (0, 2), (1, 3), (2, 4), (3, 4), (4, 5), (5, 6), (6, 7), (2, 7)]

    angles = np.linspace(np.pi / 2, np.pi / 2 + 2 * np.pi, n, endpoint=False)
    coords = [np.array([radius * np.cos(a), radius * np.sin(a), 0.0]) for a in angles]

    edge_map: dict[tuple[int, int], Line] = {}
    edge_vg = VGroup()
    for u, v in edges:
        hot = (u == poked_node or u in informed) and (v == poked_node or v in informed)
        ln = Line(
            coords[u],
            coords[v],
            stroke_color=ACCENT_AMBER if hot else BORDER_HAIRLINE,
            stroke_width=2.6 if hot else 1.4,
        )
        edge_map[(u, v)] = ln
        edge_vg.add(ln)

    node_vg = VGroup()
    node_refs: list[VGroup] = []
    for i in range(n):
        if i == poked_node:
            stroke, fill = ACCENT_PLUM, SURFACE_ELEVATED
        elif i in informed:
            stroke, fill = ACCENT_AMBER, SURFACE_ELEVATED
        else:
            stroke, fill = INK_MUTED, SURFACE_DARK
        c = Circle(radius=0.28, stroke_color=stroke, stroke_width=2.4, fill_color=fill, fill_opacity=1.0)
        c.move_to(coords[i])
        t = Text(f"G{i+1}", font=FONT_MONO, font_size=14, color=INK_WHITE, weight="BOLD")
        t.move_to(coords[i])
        nv = VGroup(c, t)
        node_vg.add(nv)
        node_refs.append(nv)

    return VGroup(edge_vg, node_vg), node_refs, edge_map

