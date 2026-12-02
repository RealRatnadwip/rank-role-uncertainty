"""FFprobe & audio/video technical validation tests for rendered RST MP4 deliverables."""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
import unittest
from pathlib import Path

import soundfile as sf
import numpy as np

VIDEO_ROOT = Path(__file__).resolve().parents[2]
EXPORTS_DIR = VIDEO_ROOT / "exports"
AUDIO_DIR = VIDEO_ROOT / "assets" / "audio"
_IS_WIN = sys.platform == "win32"
FFPROBE = str(Path.home() / ".local" / "bin" / "ffprobe.exe") if _IS_WIN else (shutil.which("ffprobe") or str(Path.home() / ".local" / "bin" / "ffprobe"))


def ffprobe_json(path: Path) -> dict:
    out = subprocess.check_output(
        [FFPROBE, "-v", "error", "-show_format", "-show_streams", "-of", "json", str(path)],
        text=True,
    )
    return json.loads(out)


class TestRenderedExports(unittest.TestCase):
    def test_long_form_export_specs(self) -> None:
        mp4 = EXPORTS_DIR / "rst-long-form.mp4"
        if not mp4.exists():
            self.skipTest("rst-long-form.mp4 not rendered yet")
        info = ffprobe_json(mp4)
        streams = {s["codec_type"]: s for s in info["streams"]}
        self.assertIn("video", streams)
        self.assertIn("audio", streams)
        self.assertIn("subtitle", streams)

        v = streams["video"]
        self.assertEqual(int(v["width"]), 1920)
        self.assertEqual(int(v["height"]), 1080)
        self.assertEqual(v["codec_name"], "h264")
        num, den = map(int, v["r_frame_rate"].split("/"))
        self.assertAlmostEqual(num / den, 30.0, places=2)

        a = streams["audio"]
        self.assertEqual(a["codec_name"], "aac")
        self.assertEqual(int(a["sample_rate"]), 48000)

        dur = float(info["format"]["duration"])
        self.assertGreaterEqual(dur, 420.0)
        self.assertLessEqual(dur, 560.0)

    def test_short_form_export_specs(self) -> None:
        mp4 = EXPORTS_DIR / "rst-short-form.mp4"
        if not mp4.exists():
            self.skipTest("rst-short-form.mp4 not rendered yet")
        info = ffprobe_json(mp4)
        streams = {s["codec_type"]: s for s in info["streams"]}
        self.assertIn("video", streams)
        self.assertIn("audio", streams)
        self.assertIn("subtitle", streams)

        v = streams["video"]
        self.assertEqual(int(v["width"]), 1080)
        self.assertEqual(int(v["height"]), 1920)
        self.assertEqual(v["codec_name"], "h264")
        num, den = map(int, v["r_frame_rate"].split("/"))
        self.assertAlmostEqual(num / den, 30.0, places=2)

        dur = float(info["format"]["duration"])
        self.assertGreaterEqual(dur, 48.0)
        self.assertLessEqual(dur, 72.0)

    def test_audio_masters_no_clipping_and_audible(self) -> None:
        for fname in ("long_form_master.wav", "short_form_master.wav"):
            wav = AUDIO_DIR / fname
            if not wav.exists():
                self.skipTest(f"{fname} not generated yet")
            data, sr = sf.read(str(wav), dtype="float32")
            self.assertEqual(sr, 48000)
            peak = float(np.max(np.abs(data)))
            rms = float(np.sqrt(np.mean(data ** 2)))
            self.assertLess(peak, 0.99, f"Clipping detected in {fname}: peak={peak}")
            self.assertGreater(rms, 0.01, f"Audio too quiet in {fname}: rms={rms}")

    def test_no_abrupt_segment_tail_cutoffs(self) -> None:
        seg_dir = AUDIO_DIR / "segments"
        if not seg_dir.exists():
            self.skipTest("Audio segments not generated yet")
        for wav in sorted(seg_dir.glob("*.wav")):
            data, sr = sf.read(str(wav), dtype="float32")
            tail = data[-int(0.04 * sr):]
            tail_rms = float(np.sqrt(np.mean(tail ** 2)))
            self.assertLess(tail_rms, 0.005, f"Abrupt tail cutoff in {wav.name}: tail_rms={tail_rms:.5f}")


if __name__ == "__main__":
    unittest.main()
