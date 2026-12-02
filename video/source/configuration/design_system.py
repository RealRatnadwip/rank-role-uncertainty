"""Shared visual design system, palette, typography, and safe-margin geometry for RST videos."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

VIDEO_ROOT = Path(__file__).resolve().parents[2]
REPO_ROOT = VIDEO_ROOT.parent
ASSETS_DIR = VIDEO_ROOT / "assets"
FONTS_DIR = ASSETS_DIR / "fonts"
IMAGES_DIR = ASSETS_DIR / "images"
AUDIO_DIR = ASSETS_DIR / "audio"
MUSIC_DIR = ASSETS_DIR / "music"
SFX_DIR = ASSETS_DIR / "sfx"
RENDERS_DIR = VIDEO_ROOT / "renders"
EXPORTS_DIR = VIDEO_ROOT / "exports"

# Restrained Editorial & Technical Palette
BG_CHARCOAL = "#0D0E12"
SURFACE_DARK = "#16181F"
SURFACE_ELEVATED = "#1E222D"
BORDER_HAIRLINE = "#2C3242"

INK_WHITE = "#F1EFEA"
INK_MUTED = "#94A3B8"
INK_DIM = "#64748B"

ACCENT_COBALT = "#5B82C4"      # G1 / Rank / Primary visibility
ACCENT_PLUM = "#A970B8"        # G2 / Role / Emotional support
ACCENT_TEAL = "#38A3A5"        # G3 / Practical / Support / Covariance
ACCENT_AMBER = "#D9822B"       # G4 / Poke / Cascade / Alert
ACCENT_VERIFIED = "#4ADE80"    # Lean 4 formally verified indicator
ACCENT_CRIMSON = "#E05A5A"     # Inequality violation / fallacy highlight

PARTNER_COLORS = [
    ACCENT_COBALT,
    ACCENT_PLUM,
    ACCENT_TEAL,
    ACCENT_AMBER,
]

# Typography families (with safe system fallbacks if local TTFs aren't loaded)
FONT_SERIF = "Source Serif 4"
FONT_SANS = "IBM Plex Sans"
FONT_MONO = "IBM Plex Mono"


def register_project_fonts() -> None:
    """Register bundled SIL OFL fonts with Pango/Manim so exact families load without fallback."""
    if not FONTS_DIR.exists():
        return
    try:
        import manimpango
        for ttf in sorted(FONTS_DIR.glob("*.ttf")):
            manimpango.register_font(str(ttf))
    except Exception:
        pass


register_project_fonts()


@dataclass(frozen=True)
class FormatSpec:
    name: str
    pixel_width: int
    pixel_height: int
    frame_rate: int
    frame_width: float
    frame_height: float
    safe_margin_x: float
    safe_margin_top: float
    safe_margin_bottom: float


LONG_FORM_SPEC = FormatSpec(
    name="long-form",
    pixel_width=1920,
    pixel_height=1080,
    frame_rate=30,
    frame_width=14.222222,
    frame_height=8.0,
    safe_margin_x=0.80,
    safe_margin_top=0.55,
    safe_margin_bottom=0.95,
)

SHORT_FORM_SPEC = FormatSpec(
    name="short-form",
    pixel_width=1080,
    pixel_height=1920,
    frame_rate=30,
    frame_width=9.0,
    frame_height=16.0,
    safe_margin_x=0.65,
    safe_margin_top=1.55,
    safe_margin_bottom=2.85,
)
