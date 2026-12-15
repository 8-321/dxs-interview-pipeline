import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PY = sys.executable


class PipelineTest(unittest.TestCase):
    def test_build_and_finalize_timeline(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            clips = tmp / "timeline_clips.json"
            edit_map = tmp / "edit_map.json"
            timeline = tmp / "timeline.json"

            subprocess.run([PY, ROOT / "pipeline/build_timeline.py",
                            "--units", ROOT / "sample/units.demo.json",
                            "--select", ROOT / "sample/select.demo.json",
                            "--out", clips, "--edit-map", edit_map],
                           check=True, capture_output=True)
            subprocess.run([PY, ROOT / "pipeline/finalize_timeline.py",
                            "--in", clips, "--out", timeline],
                           check=True, capture_output=True)

            data = json.loads(timeline.read_text(encoding="utf-8"))
            self.assertEqual(len(data), 9)
            self.assertEqual(data[0]["id"], "TITLE")
            self.assertEqual(data[-1]["id"], "END")
            self.assertEqual([c["id"] for c in data[1:-1]], [f"S{i:02d}" for i in range(1, 8)])
            em = json.loads(edit_map.read_text(encoding="utf-8"))
            self.assertAlmostEqual(em["total"], 23.21, places=2)
            self.assertEqual(len(em["beats"]), 6)

    def test_story_core_compiles_demo(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            shutil.copy(ROOT / "remotion/story_core.py", tmp / "story_core.py")
            shutil.copy(ROOT / "remotion/project.json", tmp / "project.json")
            r = subprocess.run(
                [PY, str(tmp / "story_core.py"),
                 str(ROOT / "sample/timeline.demo.json"),
                 str(ROOT / "sample/scenes_demo.py")],
                cwd=tmp, capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stderr)

            shots = json.loads((tmp / "src/data/shots.json").read_text(encoding="utf-8"))
            self.assertAlmostEqual(shots["total"], 30.81, places=2)
            self.assertEqual(int(round(shots["total"] * 24)), 739)
            self.assertEqual(len(shots["scenes"]), 7)
            blocks = shots["blocks"]
            self.assertTrue(all(b.get("scene") for b in blocks), "every moment must be covered by a scene")
            self.assertAlmostEqual(blocks[0]["t0"], 0.0, places=3)
            self.assertAlmostEqual(blocks[-1]["t1"], shots["total"], places=2)
            for a, b in zip(blocks, blocks[1:]):
                self.assertAlmostEqual(a["t1"], b["t0"], places=2)
            self.assertGreater(len(shots["subs"]), 0)
            self.assertTrue((tmp / "sfx.json").exists())
            self.assertTrue((tmp / "keyframes.json").exists())

    def test_demo_has_no_personal_identifiers(self):
        banned = ["E:\\", "C:\\Users", "手机号", "微信号", "学号"]
        for path in [ROOT / "sample", ROOT / "pipeline", ROOT / "remotion/story_core.py"]:
            files = [path] if path.is_file() else [p for p in path.rglob("*") if p.is_file()]
            for f in files:
                text = f.read_text(encoding="utf-8", errors="ignore")
                for word in banned:
                    self.assertNotIn(word, text, f"{word!r} found in {f}")


if __name__ == "__main__":
    unittest.main()
