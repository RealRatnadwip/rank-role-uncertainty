"""Timing helper aligning Manim animations to narration beat timestamps."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from source.configuration.design_system import AUDIO_DIR

MANIFEST_PATH = AUDIO_DIR / "timing_manifest.json"


def load_timing_manifest() -> dict[str, Any]:
    if MANIFEST_PATH.exists():
        return json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    return {}


def get_scene_schedule(video_key: str, scene_id: str, fallback_duration: float) -> tuple[float, dict[str, float]]:
    """Return (scene_duration, {beat_id: relative_start_sec}) from timing_manifest.json."""
    data = load_timing_manifest().get(video_key, {})
    scenes = data.get("scenes", {})
    if scene_id not in scenes:
        return fallback_duration, {}
    sc = scenes[scene_id]
    s_start = float(sc["start"])
    s_dur = float(sc["duration"])
    beats = {
        b["beat"]: round(float(b["start"]) - s_start, 4)
        for b in data.get("beats", [])
        if b.get("scene") == scene_id
    }
    return s_dur, beats


class SceneClock:
    """Tracks actual Manim renderer time and aligns animations precisely to audio beats."""

    def __init__(self, scene: Any, total_duration: float, beat_offsets: dict[str, float]) -> None:
        self.scene = scene
        self.total_duration = total_duration
        self.beat_offsets = beat_offsets
        self.elapsed = 0.0

    def now(self) -> float:
        try:
            return float(self.scene.renderer.time)
        except Exception:
            return self.elapsed

    def play(self, *anims: Any, run_time: float = 1.0, **kwargs: Any) -> None:
        self.scene.play(*anims, run_time=run_time, **kwargs)
        self.elapsed = self.now()

    def wait(self, duration: float) -> None:
        if duration > 1.0 / 30.0:
            self.scene.wait(duration, frozen_frame=True)
            self.elapsed = self.now()

    def sync_to(self, beat_id: str, lead: float = 0.0) -> None:
        """Wait until the target beat offset (minus optional visual lead time)."""
        if beat_id not in self.beat_offsets:
            return
        target = max(0.0, self.beat_offsets[beat_id] - lead)
        cur = self.now()
        if target > cur + (1.0 / 30.0):
            self.wait(target - cur)

    def finish(self) -> None:
        """Hold cleanly until the exact end of the scene audio span."""
        rem = self.total_duration - self.now()
        if rem > 1.0 / 30.0:
            self.wait(rem)
