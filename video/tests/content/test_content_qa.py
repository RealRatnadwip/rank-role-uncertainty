"""Content, subtitle, and epistemic-accuracy QA checks across scripts, SRT/VTT captions, and source map."""

from __future__ import annotations

import json
import unittest
from pathlib import Path

VIDEO_ROOT = Path(__file__).resolve().parents[2]
EXPORTS_DIR = VIDEO_ROOT / "exports"
AUDIO_DIR = VIDEO_ROOT / "assets" / "audio"
SCRIPTS_DIR = VIDEO_ROOT / "scripts"
RESEARCH_DIR = VIDEO_ROOT / "research"


class TestContentQuality(unittest.TestCase):
    def test_required_research_and_script_files_exist(self) -> None:
        required = [
            RESEARCH_DIR / "source-map.md",
            RESEARCH_DIR / "theorem-selection.md",
            RESEARCH_DIR / "mathematical-validation.md",
            SCRIPTS_DIR / "long-form" / "script.md",
            SCRIPTS_DIR / "long-form" / "narration.md",
            SCRIPTS_DIR / "long-form" / "storyboard.md",
            SCRIPTS_DIR / "long-form" / "shot-list.md",
            SCRIPTS_DIR / "short-form" / "script.md",
            SCRIPTS_DIR / "short-form" / "narration.md",
            SCRIPTS_DIR / "short-form" / "storyboard.md",
            SCRIPTS_DIR / "short-form" / "shot-list.md",
        ]
        for p in required:
            self.assertTrue(p.exists(), f"Missing required document: {p}")
            self.assertGreater(len(p.read_text(encoding="utf-8").strip()), 100)

    def test_tone_guardrails_no_parody_disclaimers(self) -> None:
        banned = ["joke paper", "mock paper", "parody", "fake science", "in this video"]
        for p in (
            SCRIPTS_DIR / "long-form" / "narration.md",
            SCRIPTS_DIR / "short-form" / "narration.md",
        ):
            txt = p.read_text(encoding="utf-8").lower()
            for phrase in banned:
                self.assertNotIn(phrase, txt, f"Disallowed phrasing '{phrase}' found in {p}")

    def test_subtitles_and_timing_manifest(self) -> None:
        manifest_path = AUDIO_DIR / "timing_manifest.json"
        if not manifest_path.exists():
            self.skipTest("timing_manifest.json not generated yet")
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        for key, srt_name, vtt_name in [
            ("long_form", "rst-long-form.srt", "rst-long-form.vtt"),
            ("short_form", "rst-short-form.srt", "rst-short-form.vtt"),
        ]:
            srt_p = EXPORTS_DIR / srt_name
            vtt_p = EXPORTS_DIR / vtt_name
            self.assertTrue(srt_p.exists())
            self.assertTrue(vtt_p.exists())
            srt_txt = srt_p.read_text(encoding="utf-8")
            vtt_txt = vtt_p.read_text(encoding="utf-8")
            self.assertTrue(vtt_txt.startswith("WEBVTT"))
            for beat in manifest[key]["beats"]:
                self.assertIn(beat["caption"], srt_txt)
                self.assertLess(beat["start"], beat["end"])


if __name__ == "__main__":
    unittest.main()
