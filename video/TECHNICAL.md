# Technical Architecture & Production Pipeline — RST Videos

This document specifies the complete toolchain, visual design system, audio/narration pipeline, modular scene architecture, rendering commands, and quality-assurance harness inside `video/`.

---

## 1. Environment & Verified Toolchain

All terminal workflows, package installations, renders, and Git operations were executed under **Git Bash**.

| Tool / Runtime | Version | Installation / Source | Purpose |
| :--- | :--- | :--- | :--- |
| **Git / Git Bash** | `2.53.0.windows.2` | System (`C:\Program Files\Git\bin\bash.exe`) | Exclusive shell for builds, scripts, and version control |
| **Lean 4 & Lake** | `4.36.0` / Lake `5.0.0` | Installed via `elan 4.5.0` (`leanprover/lean4:v4.36.0`) | Formal proof verification (`lake build`, 44 jobs, 0 `sorry`) |
| **TeX Live** | `2025` (`pdfTeX 3.141592653-2.6-1.40.27`, `latexmk`, `bibtex`) | System (`C:\texlive\2025\bin\windows`) | Monograph compilation and Manim `MathTex` vector equation typesetting |
| **Python** | `3.14.4` (`video/.venv`) | Isolated venv (`python -m venv video/.venv`) | Simulations, Manim animation, TTS synthesis, audio mastering, QA |
| **Manim Community** | `0.22.1` | `pip` in `video/.venv` (`video/requirements.txt`) | Vector mathematical animations, matrices, graphs, and 3D/2D transformations |
| **FFmpeg & FFprobe** | `9.1-essentials_build` (Gyan.dev) | Installed to `~/.local/bin/{ffmpeg,ffprobe}.exe` | Frame normalization, scene concatenation, ASS subtitle burn-in, AAC muxing, stream validation |
| **edge-tts** | `7.4.2` | `pip` in `video/.venv` | Neural voice synthesis (`en-US-AndrewNeural`, rate `-4%`, pitch `-2Hz`) |
| **NumPy / SciPy / Matplotlib / SoundFile / Pillow** | `2.5.5` / `1.18.1` / `3.11.2` / `0.14.0` / `13.0.0` | `pip` in `video/.venv` | RST simulation validation, procedural ambient music & SFX synthesis, image/frame inspection |

### Antigravity Skills Evaluated

- `managing-python-dependencies` (`C:\Users\iCON\.gemini\config\skills\managing-python-dependencies\SKILL.md`): Applied to enforce isolated virtual environment management (`video/.venv` + frozen `video/requirements.txt`) rather than global `pip install`.
- Marketplace search for external video/TTS plugins returned cloud API services requiring separate accounts/keys (`invideo`, `kling-ai`, `gemini-api`, `scriptivox`); per local-reproducibility guidelines, all animation, audio synthesis, captioning, and rendering run locally via open/free tools.

---

## 2. Production Architecture

```text
video/
├── README.md, TECHNICAL.md, CHANGELOG.md, requirements.txt, .gitignore
├── research/
│   ├── source-map.md              # 1-to-1 traceability to paper, Lean, and Python
│   ├── theorem-selection.md       # Narrative curation & epistemic framing
│   └── mathematical-validation.md # Independent numerical verification ledger
├── scripts/
│   ├── long-form/{script,narration,storyboard,shot-list}.md
│   └── short-form/{script,narration,storyboard,shot-list}.md
├── assets/
│   ├── LICENSES.md                # Font & Wikimedia Commons provenance/licenses
│   ├── fonts/                     # Inter, IBM Plex Mono, Source Serif 4 (SIL OFL)
│   ├── images/                    # Archival portraits & editorial photography
│   ├── audio/                     # Per-beat WAVs, timing_manifest.json, mastered tracks
│   ├── music/                     # Synthesized D-minor-9 documentary ambient beds
│   └── sfx/                       # Synthesized mechanical clicks, pings, low reveals
├── source/
│   ├── configuration/
│   │   ├── design_system.py       # Shared palette, fonts, FormatSpec safe margins
│   │   ├── manim_long.cfg         # 1920x1080 @ 30 FPS (16:9)
│   │   └── manim_short.cfg        # 1080x1920 @ 30 FPS (9:16)
│   ├── components/
│   │   ├── editorial.py           # Epistemic badges, photo plates, chat cards, end cards
│   │   └── math_viz.py            # Role matrices, proportional weight bars, graphs, bases
│   └── scenes/
│       ├── timing.py              # Beat-locked SceneClock driven by timing_manifest.json
│       ├── lf_01_04.py            # Scenes 01–04 (Cold Open through w99)
│       ├── lf_05_08.py            # Scenes 05–08 (Uncertainty through Conclusion)
│       └── short_form_scene.py    # Vertical 9:16 hook & CTA composition
├── tools/scripts/
│   ├── fetch_assets.py            # Font & Wikimedia Commons downloader + license logger
│   ├── generate_audio.py          # Narration TTS, SRT/VTT, ambient music, SFX, mastering
│   └── build_videos.py            # Manim render, ASS caption burn-in, MP4 muxing
├── tests/
│   ├── mathematical/test_video_math.py
│   ├── rendering/test_renders.py
│   └── content/test_content_qa.py
├── renders/                       # Gitignored intermediate clips & preview renders
└── exports/
    ├── rst-long-form.mp4          # Final 16:9 deliverable (gitignored binary)
    ├── rst-long-form.{srt,vtt}    # Time-aligned subtitle sidecars
    ├── rst-short-form.mp4         # Final 9:16 deliverable (gitignored binary)
    └── rst-short-form.{srt,vtt}   # Time-aligned subtitle sidecars
```

---

## 3. Visual Design System

### Color Palette

| Token | Hex | Role |
| :--- | :--- | :--- |
| `BG_CHARCOAL` | `#0D0E12` | Primary canvas background (warm dark obsidian) |
| `SURFACE_DARK` | `#16181F` | Panel and matrix cell fills |
| `SURFACE_ELEVATED` | `#1E222D` | Highlighted leader cells and active cards |
| `BORDER_HAIRLINE` | `#2C3242` | Subtle structural borders and axes |
| `INK_WHITE` | `#F1EFEA` | Primary headings, equations, labels |
| `INK_MUTED` | `#94A3B8` | Secondary labels and citations |
| `ACCENT_COBALT` | `#5B82C4` | $G_1$ / Rank observable $\hat{R}$ / Established Math |
| `ACCENT_PLUM` | `#A970B8` | $G_2$ / Role observable $\hat{L}(\gamma)$ / RST Formalization |
| `ACCENT_TEAL` | `#38A3A5` | $G_3$ / Covariance / Simulation curves |
| `ACCENT_AMBER` | `#D9822B` | $G_4$ / Poke $\mathcal{P}$ / Cascades / Open Empirical Hypotheses |
| `ACCENT_VERIFIED` | `#4ADE80` | Lean 4 formally verified indicators |

### Typography & Safe Margins

- **Display / Titles**: `Source Serif 4` (Bold)
- **Body / UI Labels / Captions**: `IBM Plex Sans` (Regular / Bold)
- **Numerical Labels / Badges / Code**: `IBM Plex Mono` (Regular / Medium)
- **Mathematical Equations**: Vector `MathTex` compiled via TeX Live 2025 (`amsmath`, `amssymb`)
- **Long-Form Safe Zone (`1920 × 1080`)**: Horizontal margin `110 px`, top `80 px`, bottom caption margin `44 px` (`MarginL/R = 120 px`, `FontSize = 38`).
- **Short-Form Safe Zone (`1080 × 1920`)**: Top `180 px`, horizontal `85 px`, bottom `340 px` clear for mobile UI; ASS captions placed at `MarginV = 370 px` (`FontSize = 48`).

---

## 4. Audio, Music, SFX & Caption Pipeline

1. **Narration**: `video/tools/scripts/generate_audio.py` synthesizes every beat individually via `edge-tts` (`en-US-AndrewNeural`, rate `-4%`, pitch `-2Hz`), converts to `48 kHz` mono PCM WAV, inserts exact deliberate pauses (`0.25s–1.80s`), and emits `video/assets/audio/timing_manifest.json`.
2. **Original Music & SFX**: Synthesized locally in `numpy`/`scipy`:
   - *Music*: Warm low-pass filtered (`750 Hz`) D-minor-9 ambient progression (`rst_ambient_{long,short}.wav`), automatically ducked beneath speech via smoothed RMS activity gating.
   - *SFX*: Mechanical matrix click (`click_matrix.wav`), low-frequency fifth cue (`reveal_low.wav`), soft poke tone (`poke_ping.wav`), and filtered transition air (`whoosh_soft.wav`).
3. **Mastering**: Stereo WAV masters (`long_form_master.wav`, `short_form_master.wav`) peak-limited below `0.92` (`< 0 dBFS`, zero clipping) and encoded to `AAC 192 kbps @ 48 kHz`.
4. **Captions**: Generated directly from measured audio beat boundaries into `.srt`, `.vtt`, and pixel-exact `.ass` files (both burned-in and muxed as `mov_text` soft subtitle streams).

---

## 5. Reproducible Rendering & Verification Commands

Run in **Git Bash** from the repository root:

```bash
# Optional: verify existing RST project (Lean 4 + Python tests)
export PATH="$HOME/.local/bin:$HOME/.elan/bin:$PATH"
(cd lean && lake build)
video/.venv/Scripts/python.exe -m unittest discover -s tests -v

# Video production pipeline
video/.venv/Scripts/python.exe video/tools/scripts/fetch_assets.py
video/.venv/Scripts/python.exe video/tools/scripts/generate_audio.py

# Low-resolution preview renders (854x480 / 540x960 @ 15 FPS)
video/.venv/Scripts/python.exe video/tools/scripts/build_videos.py --all --preview

# Full production renders (1920x1080 & 1080x1920 @ 30 FPS, H.264 CRF 18, AAC 192k)
video/.venv/Scripts/python.exe video/tools/scripts/build_videos.py --all

# Automated mathematical, rendering, and content QA
video/.venv/Scripts/python.exe -m unittest discover -s video/tests -v
```
