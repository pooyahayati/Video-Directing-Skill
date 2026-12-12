"""Regression checks for the installable skill's offline tools. Run with unittest discover."""
import base64
import html
import json
from html.parser import HTMLParser
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


SKILL = Path(__file__).resolve().parents[1] / "video-directing"
PNG = base64.b64decode("iVBORw0KGgoAAAANSUhEUgAAAAIAAAACCAIAAAD91JpzAAAAEklEQVR4nGP4/yBVMyKLAUIBADFdBl/fn5ctAAAAAElFTkSuQmCC")


def run_tool(name, *args):
    return subprocess.run([sys.executable, "-B", str(SKILL / "scripts" / name), *map(str, args)],
                          capture_output=True, encoding="utf-8", check=False)


class Images(HTMLParser):
    def __init__(self):
        super().__init__()
        self.sources = []
        self.views = {}

    def handle_starttag(self, tag, attrs):
        if tag == "img":
            self.sources.append(dict(attrs))
        if tag == "input" and dict(attrs).get("name") == "board-view":
            control = dict(attrs)
            self.views[control["id"]] = "checked" in control


class StoryboardTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        (self.root / "frame.png").write_bytes(PNG)
        self.plan = self.root / "plan.json"
        self.output = self.root / "board.html"
        self.panel = {"file": "frame.png", "label": "Start & hold", "alt": "A boat beside the leaf."}
        self.shot = {"shot_id": "S01", "edit_range_s": [0, 1], "action": "Hold the bow in view.",
                     "sound_note": "One tap.", "panels": [self.panel]}
        self.record = {"title": "Rain & paper", "delivery_aspect": "9:16", "shots": [self.shot]}

    def render(self):
        self.plan.write_text(json.dumps(self.record), encoding="utf-8")
        return run_tool("storyboard.py", self.plan, self.output)

    def test_self_contained_ordered_board_and_shared_endpoint(self):
        self.record["shots"].append(dict(self.shot, shot_id="S02", edit_range_s=[1, 5],
                                         panels=[self.panel, dict(self.panel, label="Landing")]))
        result = self.render()
        self.assertEqual(result.returncode, 0, result.stderr)
        page = self.output.read_text(encoding="utf-8")
        images = Images()
        images.feed(page)
        self.assertEqual(images.views, {"pictures-only": True, "directors-notes": False})
        self.assertEqual(len(images.sources), 3)
        for img in images.sources:
            self.assertEqual(base64.b64decode(img["src"].split(",", 1)[1]), PNG)
        self.assertLess(page.index("S01"), page.index("S02"))
        self.assertIn("Rain &amp; paper", page)
        self.assertIn("Start &amp; hold", page)
        self.assertIn("1–5 s", page)

    def test_incomplete_revisions_preserve_the_last_viewable_board(self):
        self.assertEqual(self.render().returncode, 0)
        approved = self.output.read_bytes()
        for change in ({"panels": []}, {"panels": [dict(self.panel, file="missing.png")]},
                       {"edit_range_s": [4, 4]}, {"edit_range_s": [0, float("nan")]}):
            with self.subTest(change=change):
                self.record["shots"] = [dict(self.shot, **change)]
                self.assertNotEqual(self.render().returncode, 0)
                self.assertEqual(self.output.read_bytes(), approved)
        self.record["shots"] = [self.shot]
        damaged = bytearray(PNG)
        damaged[damaged.index(b"IDAT") + 4] ^= 1
        for invalid_image in (PNG[:24], damaged):
            with self.subTest(invalid_image_size=len(invalid_image)):
                (self.root / "frame.png").write_bytes(invalid_image)
                self.assertNotEqual(self.render().returncode, 0)
                self.assertEqual(self.output.read_bytes(), approved)

    def test_duplicate_ids_and_out_of_order_shots_are_rejected(self):
        for other in (self.shot, dict(self.shot, shot_id="S02", edit_range_s=[0, 1])):
            self.record["shots"] = [dict(self.shot, edit_range_s=[1, 2]), other]
            self.assertNotEqual(self.render().returncode, 0)
        self.assertFalse(self.output.exists())

    def test_only_a_declared_upload_has_a_tool_slot(self):
        self.shot["director_note"] = "Hold until the edge is clear."
        self.shot["panels"] = [
            dict(self.panel, use="upload", slot="Opening <image>"),
            dict(self.panel, use="compare"),
            self.panel,  # Existing story panels remain usable.
        ]
        result = self.render()
        self.assertEqual(result.returncode, 0, result.stderr)
        document = self.output.read_text(encoding="utf-8")
        self.assertEqual(document.count("Opening &lt;image&gt;"), 1)
        self.assertIn(self.shot["director_note"], document)
        self.assertIn("Visual comparison", document)
        self.assertIn("Story panel", document)
        for invalid in (dict(self.panel, use="upload"), dict(self.panel, use="compare", slot="Start")):
            self.shot["panels"] = [invalid]
            self.assertNotEqual(self.render().returncode, 0)
            self.assertEqual(self.output.read_text(encoding="utf-8"), document)


class BankTests(unittest.TestCase):
    def test_everyday_queries_offer_applicable_choices(self):
        cases = [
            ("می‌خواهم تردیدش بدون حرف دیده شود", "board", {"playable-action", "prop-business"}),
            ("دختر لحظه آخر منصرف می‌شود", "script", {"playable-action", "prop-business"}),
            ("دستش به در می‌رسه ولی لحظهٔ آخر پشیمون می‌شه. چطور بی‌دیالوگ نشونش بدم؟", "board", {"playable-action", "prop-business"}),
            ("I want a first-time viewer to see whether it worked", "board", {"comparative-narrative", "demonstration-with-evidence"}),
            ("show a hand losing contact with a ticket", "video", {"hand-object-contact", "action-continuity"}),
            ("reveal a clue without moving the camera", "video", {"reveal-by-occlusion", "rack-focus"}),
            ("a character keeps waiting without saying a word", "script", {"silent-visual-payoff", "reaction-beat"}),
        ]
        for phrase, target, expected in cases:
            with self.subTest(phrase=phrase):
                result = run_tool("bank.py", "search", phrase, "--target", target, "--limit", 2)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual({line.split()[0] for line in result.stdout.splitlines()}, expected)
        self.assertEqual(run_tool("bank.py", "search", "xyzqvw").returncode, 1)

    def test_video_coverage_and_destination_lookup(self):
        result = run_tool("bank.py", "check", "--motion-coverage")
        self.assertEqual(result.returncode, 0, result.stderr)
        targets = {}
        for dest in ("still", "video"):
            result = run_tool("bank.py", "show", "Environment plate", "--target", dest)
            self.assertEqual(result.returncode, 0, result.stderr)
            targets[dest] = json.loads(result.stdout)
        self.assertEqual(targets["still"]["id"], "environment-plate")
        self.assertNotEqual(targets["still"]["cue"], targets["video"]["cue"])
        self.assertNotEqual(targets["still"]["check"], targets["video"]["check"])

    def test_legacy_catalog_and_stricter_maintenance_mode(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            bank = root / "bank"
            bank.mkdir()
            card = dict(id="slide", name="Slide", meaning="Lateral travel.", choose_when="Reveal depth.",
                        switch_when="Lock a flat frame.", direction="Slide past the post.", check="Inspect parallax.")
            book = dict(schema_version=1, group="camera", title="Travel", guide="Choose a path.",
                        targets=["video"], cards=[card])
            (bank / "travel.json").write_text(json.dumps(book))
            (root / "bank-scope.json").write_text(json.dumps({"schema_version": 1, "sections": {"Camera": {"Slide": ["slide"]}}}))
            self.assertEqual(run_tool("bank.py", "--bank", bank, "check").returncode, 0)
            strict = run_tool("bank.py", "--bank", bank, "check", "--motion-coverage")
            self.assertNotEqual(strict.returncode, 0)
            self.assertIn("slide", strict.stderr)
            self.assertEqual(run_tool("bank.py", "check", "--baseline", bank).returncode, 2)


class BeginnerFilmTests(unittest.TestCase):
    def test_approved_board_and_handoff_agree(self):
        example = SKILL.parent / "examples/one-last-drop"
        board = example / "board-v1"
        production = example / "production"
        guide = html.unescape((production / "guide.html").read_text(encoding="utf-8-sig"))
        plan = json.loads((production / "production-plan.json").read_text(encoding="utf-8-sig"))
        panels = json.loads((board / "plan.json").read_text(encoding="utf-8-sig"))
        self.assertEqual(panels["status"], "approved")
        self.assertEqual(panels["revision"], plan["board_approved_revision"])
        self.assertEqual(panels["delivery_px"], [plan["delivery"]["width_px"], plan["delivery"]["height_px"]])
        self.assertEqual(plan["kind"], "directing_plan")
        self.assertEqual(plan["prompt_language"], "en")

        with tempfile.TemporaryDirectory() as temp:
            rendered = Path(temp) / "board.html"
            result = run_tool("storyboard.py", board / "plan.json", rendered)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(rendered.read_text(encoding="utf-8"), (board / "storyboard.html").read_text(encoding="utf-8"))

        self.assertEqual([s["edit_range_s"] for s in plan["shots"]], [[0, 1], [1, 6], [6, 12]])
        self.assertEqual(plan["shots"][-1]["edit_range_s"][1], plan["delivery"]["duration_s"])
        for shot, row in zip(plan["shots"], panels["shots"], strict=True):
            with self.subTest(shot=shot["shot_id"]):
                self.assertEqual(shot["shot_id"], row["shot_id"])
                self.assertEqual(shot["edit_range_s"], row["edit_range_s"])
                self.assertEqual(shot["generation_duration_s"], 8)
                self.assertIsNone(shot["source_range_s"])
                self.assertTrue(row["panels"] and shot["inputs"] and shot["acceptance"])
                for asset in shot["inputs"]:
                    self.assertTrue((production / asset["file"]).is_file(), asset["file"])
                prompt = (production / shot["prompt_file"]).read_text(encoding="utf-8-sig").strip()
                self.assertEqual(prompt, shot["motion_prompt_en"])
                self.assertTrue(prompt)
                self.assertIn(prompt, guide)


if __name__ == "__main__":
    unittest.main()
