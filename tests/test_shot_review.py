"""Beginner handoff regressions at the file, copied text and operator-page boundaries."""
import json
from pathlib import Path
import re
import shutil
import sys
import tempfile
import unittest
from urllib.parse import unquote
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "video-directing" / "scripts"))
from bank import BANK, load_bank, load_questions, scene_choices
from production import assemble
from storyboard import compose, write_html
from test_production import Blocks


class HandoffRoundTrip(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)

    def example(self, name):
        folder = ROOT / "examples" / "production-methods" / name
        self.work = self.root / name.replace("/", "-")
        shutil.copytree(folder, self.work)
        self.source = self.work / "production.json"
        self.output = self.work / "production.html"
        self.good = self.output.read_bytes()
        self.plan = json.loads(self.source.read_text(encoding="utf-8-sig"))
        self.board = self.work / self.plan["storyboard_plan"]
        self.shots = self.plan["shots"]

    def build(self, bundle=None):
        self.source.write_text(json.dumps(self.plan, ensure_ascii=False), encoding="utf-8")
        assemble(self.source, self.output, bundle)
        page = Blocks()
        page.feed(self.output.read_text(encoding="utf-8"))
        self.blocks = page.records
        return [json.loads(self.blocks[f"shot-{i+1}-json"]) for i in range(len(self.shots))]

    def error(self, reason):
        with self.assertRaisesRegex(ValueError, reason):
            self.build()
        self.assertEqual(self.good, self.output.read_bytes())

    def test_recut_invalidates_observation_and_join_and_changes_the_copy(self):
        self.example("tutorial")
        self.assertTrue(all(s["review_status"] == "observed" for s in self.build()))
        self.shots[2]["source_range_s"] = [0, 2.75]
        first, second, third = self.build()
        self.assertNotIn("recheck_join", first)
        self.assertTrue(second["recheck_join"])
        self.assertEqual(third["review_status"], "recheck")
        self.assertNotIn("take_review", third)
        self.assertIn("از ثانیهٔ ۰ تا پیش از ۲٫۷۵", self.blocks["shot-3-text"])
        self.assertNotIn("۵٫۲۵", self.blocks["shot-3-text"])
        self.assertEqual(third["operator_text"], self.blocks["shot-3-text"])
        self.shots[2]["source_range_s"] = [2.5, 5.25]
        (self.work / "takes/recovery.mp4").write_bytes(b"replacement clip")
        self.assertEqual([x["review_status"] for x in self.build()], ["observed", "recheck", "recheck"])

    def test_still_is_not_a_take_and_pasted_times_are_not_a_second_clock(self):
        self.example("tutorial")
        self.shots[2]["take"] = "loan-panel"
        self.error("time-based")
        self.shots[2]["take"] = "pickup"
        self.shots[2]["instruction"] = "از ثانیهٔ ۲٫۵۰ تا پیش از ۵٫۲۵ انتخاب کن."
        self.error("hand-written")
        del self.shots[2]["take_review"]
        self.shots[2]["instruction"] = "Copy the approved result."
        self.assertEqual(self.build()[2]["review_status"], "unverified")

    def test_frame_count_checks_actual_sample_positions(self):
        self.example("animation")
        shot = self.shots[0]
        shot["endpoint"]["at_s"] = 2.99
        self.error("displayed frame")
        shot["endpoint"]["min_frames"] = 1
        self.error("displayed frame")
        shot["endpoint"]["at_s"] = 71 / 24
        self.build()
        shot["endpoint"]["min_frames"] = 2
        with self.assertRaisesRegex(ValueError, "displayed frame"):
            self.build()

    def test_hard_cut_gap_and_overlap_must_be_accounted_for(self):
        self.example("fiction")
        row = self.shots[1]
        row["edit_range_s"] = [4, 8]
        board = json.loads(self.board.read_text(encoding="utf-8-sig"))
        board["shots"][1]["edit_range_s"] = [4, 8]
        self.board.write_text(json.dumps(board), encoding="utf-8")
        write_html(self.work / self.plan["storyboard_file"], compose(self.board))
        self.error("gap_s")
        row["join"].update(gap_s=1, note="An intentional second of black.")
        self.error("overlap_s")
        self.shots[2]["join"].update(overlap_s=1, note="One second dissolve.")
        self.build()
        self.example("fiction/revision")
        self.assertEqual(self.build()[0]["edit_range_s"][0], 7)
        self.plan.pop("timeline_scope")
        with self.assertRaisesRegex(ValueError, "gap_s"):
            self.build()

    def test_conflicting_turn_equivalent_wording_and_discarded_movement(self):
        self.example("fiction")
        beats = self.shots[0]["direction"]["beats"]
        beats[1]["action"] = "The eyes shift first, then the chin turns to screen left, away from the door on screen right."
        self.error("screen direction")
        beats[1]["action"] = "Her eyes flick to the right, followed by a small turn of her chin toward the unseen door on that side."
        for beat, times in zip(beats, [[0,.1],[.1,.501],[.501,3.5],[3.5,4]]):
            beat["raw_s"] = times
        self.error("entire locked")
        for beat, times in zip(beats, [[0,.5],[.5,2.4],[2.4,3.5],[3.5,4]]):
            beat["raw_s"] = times
        self.assertIn("eyes flick", self.build()[0]["operator_text"])

    def test_motion_needs_visual_direction_and_the_requested_crop(self):
        self.example("fiction")
        self.plan["delivery"]["size"] = "1080 x 1920"
        self.error("aspect ratio")
        self.plan["delivery"]["size"] = "640 × 360"
        self.shots[0]["technique_ids"] = ["silence"]
        self.error("video technique")

    def test_sound_and_direction_checks_also_work_without_a_linked_board(self):
        self.example("fiction")
        self.plan.pop("storyboard_plan")
        shot = self.shots[0]
        shot["direction"]["native_audio"] = "The actor speaks with visible lip sync."
        self.error("native_audio conflicts")
        shot.pop("audio_mode")
        shot["audio"] = "Silent. No native dialogue."
        self.error("native_audio conflicts")
        shot["audio_mode"] = "native"
        shot["audio"] = "One line, then silence."
        shot["direction"]["light"] = "Make the lighting look wonderful."
        self.error("light is a placeholder")
        shot["direction"]["light"] = "Soft left light stays on the near cheek."
        self.assertIn("visible lip sync", self.build()[0]["operator_text"])

    def test_rendered_board_and_input_roles_in_both_directions(self):
        self.example("fiction")
        current = self.plan["storyboard_file"]
        self.plan["storyboard_file"] = "board-v1.html"
        self.error("stale")
        self.plan["storyboard_file"] = current
        shot = self.shots[0]
        tool = self.plan["tools"][shot["tool"]]
        tool["slots"]["image_reference"] = "Look"
        tool["slot_limits"] = {"image_reference": 1}
        item = shot["inputs"][1]
        item["role"] = "image_reference"
        self.error("board-only")
        item["asset"] = "ticket-ref"
        self.error("approved_reference")
        item["approved_reference"] = "Owner approved this separate texture reference."
        shot["inputs"].append(dict(item))
        self.error("slot limit")
        shot["inputs"].pop()
        self.assertEqual(self.build()[0]["resources"][1]["slot"], "Look")
        guide = self.work / "art/face-turn-board.png"
        shutil.copyfile(self.work / "art/ticket-flat.png", guide)
        with self.assertRaisesRegex(ValueError, "stale"):
            self.build()

    def test_portable_bundle_reopens_under_another_root_with_only_project_media(self):
        for name in ("fiction","rain","crescent","tutorial","animation","music"):
            with self.subTest(name=name):
                self.example(name)
                (self.work / "private.txt").write_text("unrelated")
                self.plan["assets"]["unused"] = {"file":"private.txt"}
                bundle = self.root / (name + ".zip")
                before = self.build(bundle)
                target = self.root / ("moved " + name)
                with ZipFile(bundle) as z:
                    self.assertNotIn("private.txt", z.namelist())
                    z.extractall(target)
                with self.assertRaisesRegex(ValueError,"new ZIP"):
                    self.build(bundle)
                assemble(target / "production.json", target / "rebuilt.html")
                doc = (target / "production.html").read_text(encoding="utf-8")
                self.assertEqual(doc, (target / "rebuilt.html").read_text(encoding="utf-8"))
                for url in re.findall(r'href="(?!#)([^"]+)"', doc):
                    self.assertTrue((target / unquote(url)).is_file(), url)
                for i, packet in enumerate(before,1):
                    self.assertEqual(packet["scope"], "shot")
                    self.assertEqual(packet["operator_text"], self.blocks[f"shot-{i}-text"])

    def test_migrated_boat_is_distinct_from_the_legacy_plan(self):
        folder = ROOT / "examples" / "one-last-drop"
        with self.assertRaisesRegex(ValueError, "export"):
            assemble(folder / "production/production-plan.json", self.root / "hint.html")
        assemble(folder / "production.json", self.root / "boat.html", self.root / "portable.zip")
        with ZipFile(self.root / "portable.zip") as archive:
            archive.extractall(self.root / "moved")
        assemble(self.root / "moved/production.json", self.root / "moved/copy.html")
        plan = json.loads((self.root / "moved/production.json").read_text(encoding="utf-8"))
        self.assertEqual([s["source_range_s"] for s in plan["shots"]], [None]*3)
        self.assertEqual([s["edit_range_s"] for s in plan["shots"]], [[0,1],[1,6],[6,12]])


class ArtSearch(unittest.TestCase):
    def test_user_constraints_and_operational_intent(self):
        _, entries = load_bank(BANK)
        questions = load_questions(BANK, entries)
        for text, key, target in [
            ("حرکت سایه","dynamic-lighting","board"), ("برش روی حرکت","cut-on-action","edit"),
            ("تداوم حرکت","action-continuity","board"), ("هماهنگی لب","lip-sync","audio"),
            ("A window reflection masks the bottle label","reflective-product-lighting","still"),
            ("The same actor changes coat each time","prop-continuity-reference","board"),
            ("How do I make two friends reconcile without a line?","playable-action","script"),
        ]:
            self.assertIn(key, scene_choices(text, questions, target), text)
            self.assertIn(target, entries[key].targets)
        self.assertNotIn("dolly-in", scene_choices("reveal a clue without moving the camera", questions))
        for text in ("How do I cut this audio file into two equal parts?", "What time does the store open next week?",
                     "کجا صدا رو روی فایل ذخیره کنم؟", "چطور اولین عکس این محصول رو بارگذاری کنم؟"):
            self.assertFalse(scene_choices(text, questions),text)
