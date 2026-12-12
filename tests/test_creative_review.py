"""Cross-check a director's intent, the actual cut and the copy-ready handoff."""
import copy
import json
from pathlib import Path
import shutil
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "video-directing"
EXAMPLES = ROOT / "examples" / "production-methods"
sys.path.insert(0, str(SKILL / "scripts"))
from bank import BANK, load_bank, load_questions, scene_choices
from production import assemble
from storyboard import compose
from test_directing import run_tool


class SceneQueries(unittest.TestCase):
    def test_natural_phrasing_reaches_both_choices_and_specific_checks(self):
        cases = [
            ("script", ("cold-open", "progressive-reveal"),
             "شروع فیلم کسل‌کننده است، چطور از همان اول کنجکاوی بسازم؟", "How do I make the opening more intriguing?"),
            ("board", ("leading-lines", "reveal-by-occlusion"),
             "چطور کاری کنم چشم اول به محصول بیفته؟", "How do I get viewers to look at the product first?"),
            ("edit", ("fast-paced-editing", "slow-paced-editing"),
             "وسط فیلم کش میاد و ریتم می‌افته", "The middle drags and the pacing goes flat"),
            ("board", ("wide-shot", "insert-shot"),
             "همه نماها شبیه هم شدن، چطور تنوع بصری بدم؟", "How do I add visual variety when all the shots look alike?"),
            ("script", ("setup-and-payoff", "plant-and-misdirection"),
             "آخرش چطور غافلگیرکننده ولی منطقی باشه؟", "How can I make the ending surprising but earned?"),
            ("edit", ("match-cut", "cut-on-action"),
             "چطور چشم بیننده رو بعد از کات هدایت کنم؟", "How do I guide the viewer's eye across a cut?"),
            ("board", ("insert-shot", "text-safe-composition"),
             "چطور جزئیات مهم روی گوشی گم نشن؟", "How do I keep the important detail readable on a phone?"),
            ("audio", ("silence", "sound-perspective"),
             "کجا صدا رو قطع کنم تا لحظه تأثیرگذارتر بشه؟", "Where should I drop the sound to make the moment hit harder?"),
        ]
        _, entries = load_bank(BANK)
        for target, pair, fa, en in cases:
            for term in (fa, en):
                with self.subTest(term=term):
                    result = run_tool("bank.py", "search", term, "--target", target, "--limit", 3)
                    self.assertEqual(result.returncode, 0, result.stderr)
                    self.assertEqual([line.split()[0] for line in result.stdout.splitlines()][:2], list(pair))
            for key in pair:
                for field in ("cues", "checks"):
                    self.assertTrue(entries[key].card[field][target].strip(), (key, field))

    def test_conversation_exact_names_and_near_misses(self):
        _, entries = load_bank(BANK)
        questions = load_questions(BANK, entries)
        for phrase in ("هنوز منتظر است", "هنوز منتظره", "هنوز مُنتَظره"):
            self.assertIn("silent-visual-payoff", scene_choices(phrase, questions))
        for query in ("opening hours of a store", "which phone should I buy", "quiet studio rental",
                      "a list of camera brands", "یه دوربین جدید لازم دارم", "قیمت گوشی چنده",
                      "رنگ محصول آبی است", "وسط اتاق یک میز هست"):
            self.assertFalse(scene_choices(query, questions), query)
        self.assertIn("reveal-by-occlusion", scene_choices("hide the design until a sheet lifts", questions))
        exact = run_tool("bank.py", "show", "insert-shot", "--target", "board")
        self.assertEqual(json.loads(exact.stdout)["id"], "insert-shot")

    def test_destination_breaks_ties_for_a_long_question(self):
        query = "I want the subject to get attention first. How can I get the eye across the cut?"
        for target, expected in (("edit", "match-cut"), ("board", "leading-lines")):
            result = run_tool("bank.py", "search", query, "--target", target, "--limit", 1)
            self.assertEqual(result.stdout.split()[0], expected, target)


class LinkedBoard(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name) / "scene"
        shutil.copytree(EXAMPLES / "fiction", self.root)
        self.source = self.root / "production.json"
        self.plan = json.loads(self.source.read_text(encoding="utf-8-sig"))
        self.board_path = self.root / self.plan["storyboard_plan"]
        self.board = json.loads(self.board_path.read_text(encoding="utf-8-sig"))
        self.output = self.root / "latest.html"
        assemble(self.source, self.output)
        self.good = self.output.read_bytes()

    def rebuild(self):
        self.board_path.write_text(json.dumps(self.board), encoding="utf-8")
        self.source.write_text(json.dumps(self.plan), encoding="utf-8")
        assemble(self.source, self.output)

    def rejected(self, reason):
        with self.assertRaisesRegex(ValueError, reason):
            self.rebuild()
        self.assertEqual(self.output.read_bytes(), self.good)

    def test_opposite_omitted_and_discarded_turns_do_not_pass(self):
        direction = self.plan["shots"][0]["direction"]
        beats = direction["beats"]
        approved = beats[1]["action"]
        for replacement in ("Turn the head to screen left, away from the door.",
                            "Stay perfectly still throughout. Her gaze never leaves the camera.",
                            "The eyes shift and the chin turns to the left."):
            with self.subTest(text=replacement):
                # Correct words in unrelated fields, the opening handle and the tail do not count.
                direction["light"] = "Hold the warm band on screen right."
                direction["camera"] = "Pan to the right."
                beats[0]["action"] = beats[-1]["action"] = approved
                beats[1]["action"] = replacement
                self.rejected("S01: board cues missing")
        beats[1]["action"] = "The eyes shift and the chin turns."
        beats[2]["action"] = "Hold on screen right."
        self.rejected("S01: board cues missing")

    def test_placeholders_in_each_field_are_local_and_actionable(self):
        first = self.plan["shots"][0]
        for field, value in (("camera", "Cinematic."), ("light", "Beautiful."), ("action", "Looks great."),
                             ("acceptance", "Nice."), ("camera", "سینمایی!")):
            with self.subTest(field=field):
                shot = self.plan["shots"][0] = copy.deepcopy(first)
                if field == "action":
                    shot["direction"]["beats"][1]["action"] = value
                elif field == "acceptance":
                    shot[field] = value
                else:
                    shot["direction"][field] = value
                self.rejected(f"S01: {field} is a placeholder")

    def test_valid_paraphrase_and_opposite_light_are_allowed(self):
        direction = self.plan["shots"][0]["direction"]
        direction["light"] = "Hold the window light from screen left."
        direction["beats"][1]["action"] = "Her gaze moves first. Her head turns rightward."
        self.rebuild()
        self.assertIn(self.board["shots"][0]["attention"]["first"], self.output.read_text(encoding="utf-8"))

    def test_existing_edit_instruction_can_be_checked_without_a_motion_prompt(self):
        self.board["shots"][1]["action_cues"] = [["سایه"], ["به چپ"]]
        self.rebuild()
        self.plan["shots"][1]["instruction"] = "فقط در را نشان بده."
        with self.assertRaisesRegex(ValueError, "S02: board cues"):
            self.rebuild()

    def test_order_aspect_timing_missing_link_and_bad_annotations(self):
        original = self.board
        for change, reason in (({"shot_id": "S09"}, "S01: board has"),
                               ({"edit_range_s": [0, 2]}, "S01: board edit"),
                               ({"attention": {"first": "Face"}}, "S01: attention"),
                               ({"action_cues": [[]]}, "S01: action_cues"),
                               ({"action_cues": [["!"]]}, "S01: action_cues")):
            self.board = copy.deepcopy(original)
            self.board["shots"][0].update(change)
            self.rejected(reason)
        self.board = dict(original, delivery_aspect="9:16")
        self.rejected("board aspect")
        self.board = dict(original, shots=original["shots"][:-1])
        self.rejected("same shots")
        self.plan["storyboard_plan"] = "../missing.json"
        self.rejected("missing, conflicting or outside")
        del self.plan["storyboard_plan"]
        self.rebuild()  # A v1 handoff with just a board link remains valid.

    def test_declared_upload_requires_the_same_picture_and_exact_slot(self):
        panel = self.board["shots"][0]["panels"][0]
        original = dict(panel)
        panel["slot"] = "+ Add end frame"
        self.rejected("S01: board upload")
        panel["slot"] = original["slot"]
        panel["file"] = "art/face-turn-board.png"
        self.rejected("S01: board upload")
        shutil.copyfile(self.root / original["file"], self.root / "same.png")
        panel["file"] = "same.png"
        self.rebuild()

    def test_arrow_is_a_notes_overlay_and_can_never_change_upload_art(self):
        panel = self.board["shots"][0]["panels"][0]
        path = self.root / panel["file"]
        original = path.read_bytes()
        panel["arrow"] = [0.12, 0.3, 0.75, 0.7]
        self.board_path.write_text(json.dumps(self.board), encoding="utf-8")
        page = compose(self.board_path)
        self.assertEqual(page.count('class="annotation arrow"'), 1)
        self.assertIn('#pictures-only:checked~main .annotation', page)
        self.assertEqual(path.read_bytes(), original)
        for bad in ([0, 0, 0, 0], [1, True, 0, 1], [0, 1, 2, 0], [0, 0, float("nan"), 0], None, "[0,1]"):
            panel["arrow"] = bad
            self.board_path.write_text(json.dumps(self.board), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "S01: arrow"):
                compose(self.board_path)

    def test_shipped_current_boards_match_the_editable_plans(self):
        for path in EXAMPLES.glob("**/production.json"):
            record = json.loads(path.read_text(encoding="utf-8-sig"))
            board = path.with_name(record["storyboard_plan"])
            self.assertEqual(compose(board), path.with_name(record["storyboard_file"]).read_text(encoding="utf-8"), str(path))
        boat = ROOT / "examples" / "one-last-drop" / "board-v1"
        self.assertEqual(compose(boat / "plan.json"), (boat / "storyboard.html").read_text(encoding="utf-8"))
