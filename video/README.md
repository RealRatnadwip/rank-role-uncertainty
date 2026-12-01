# RST Video Production — Two-Format Documentary & Mathematical Explainer

This isolated production workspace (`video/`) builds two finished, mathematically audited educational videos explaining **Relational Superposition Theory (RST, v1.2)**:

1. **Long-Form Documentary Explainer (`16:9`, `1920 × 1080`, `30 FPS`, ~8 min)**
   *Title:* *The Mathematics of Not Being Someone's First Choice*
   *Export:* `video/exports/rst-long-form.mp4`
2. **Short-Form Vertical Hook (`9:16`, `1080 × 1920`, `30 FPS`, ~60 s)**
   *Title:* *The (0.99, 0.01) Trap*
   *Export:* `video/exports/rst-short-form.mp4`

## Workspace Structure

```text
video/
├── README.md
├── TECHNICAL.md
├── CHANGELOG.md
├── requirements.txt
├── .gitignore
├── research/           # Claim traceability, theorem selection, numerical validation
├── scripts/            # Separate scripts, narration, storyboards, and shot lists
├── assets/             # Open fonts, licensed archival/editorial imagery, audio stems
├── source/             # Shared design system, reusable Manim components, modular scenes
├── renders/            # Intermediate scene clips and preview outputs (gitignored)
├── exports/            # Final rendered MP4 deliverables and SRT/VTT caption tracks
├── tests/              # Mathematical accuracy, rendering/FFprobe, and content QA suites
└── tools/scripts/      # Asset fetchers, TTS/sound-design generator, and assembly pipeline
```

## Quick Reproduction

From the repository root using **Git Bash**:

```bash
# 1. Activate or invoke the isolated video Python environment
video/.venv/Scripts/python.exe video/tools/scripts/fetch_assets.py
video/.venv/Scripts/python.exe video/tools/scripts/generate_audio.py
video/.venv/Scripts/python.exe video/tools/scripts/build_videos.py --all

# 2. Run mathematical, rendering, and content QA checks
video/.venv/Scripts/python.exe -m unittest discover -s video/tests -v
```

See [TECHNICAL.md](TECHNICAL.md) for the complete toolchain, dependency ledger, rendering parameters, and reproducibility notes.

