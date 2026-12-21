#!/usr/bin/env python3
"""Small offline checks for the V2 narration-to-shot synchronization gate."""
from __future__ import annotations

import array
import importlib.util
from pathlib import Path
import tempfile
import unittest
import wave

HERE = Path(__file__).resolve().parent
SPEC = importlib.util.spec_from_file_location("render_narrated_v2", HERE / "render_narrated_v2.py")
RENDERER = importlib.util.module_from_spec(SPEC)
assert SPEC and SPEC.loader
SPEC.loader.exec_module(RENDERER)


class AudioSyncTests(unittest.TestCase):
    def test_edge_trim_preserves_internal_pauses(self):
        filt = RENDERER.edge_trim_filter()
        self.assertEqual(filt.count("areverse"), 2)
        self.assertNotIn("stop_periods=-1", filt)
        self.assertIn("start_periods=1", filt)

    def test_legacy_ffmpeg_delay_filter_syntax(self):
        filt = RENDERER.segment_pad_filter()
        self.assertTrue(filt.startswith("adelay=120,"))
        self.assertNotIn("all=", filt)
        self.assertIn("atrim=duration=6", filt)

    def test_activity_bounds_detect_voice_window(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "synthetic.wav"
            rate = 48000
            silence = array.array("h", [0] * int(rate * 0.12))
            voice = array.array("h", [8000] * int(rate * 0.8))
            tail = array.array("h", [0] * int(rate * 0.2))
            samples = silence + voice + tail
            with wave.open(str(path), "wb") as out:
                out.setnchannels(1)
                out.setsampwidth(2)
                out.setframerate(rate)
                out.writeframes(samples.tobytes())
            start, end = RENDERER.pcm_voice_bounds(path)
            self.assertAlmostEqual(start, 0.12, delta=0.02)
            self.assertAlmostEqual(end, 0.92, delta=0.02)

    def test_subtitles_stay_inside_their_own_shot(self):
        rows = []
        for i in range(30):
            rows.append({"voice_start_seconds": 0.12, "voice_end_seconds": 5.58,
                         "shot_cut_seconds": 6.0, "seconds_before_cut": 0.42})
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp) / "sync.srt"
            cues = RENDERER.build_synced_srt([f"line {i}" for i in range(30)], rows, output)
            self.assertEqual(len(cues), 30)
            self.assertAlmostEqual(cues[0]["start_seconds"], 0.1)
            self.assertLess(cues[0]["end_seconds"], cues[0]["shot_cut_seconds"])
            self.assertLess(cues[-1]["end_seconds"], 180)
            self.assertEqual(len(output.read_text(encoding="utf-8").strip().split("\n\n")), 30)


if __name__ == "__main__":
    unittest.main()
