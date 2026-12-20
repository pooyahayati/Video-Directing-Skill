"""Protect the gap between a plausible suggestion and a usable shot decision."""
import json
from pathlib import Path
import shutil
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "video-directing"
EXAMPLES = ROOT / "examples/production-methods"
sys.path.insert(0, str(SKILL / "scripts"))
import bank
from directing import bind, check_choices, load_patterns
from models import profile, profiles
from production import assemble
from review import review
from test_directing import run_tool


class Decisions(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.books, cls.cards = bank.load_bank(bank.BANK)
        cls.questions = bank.load_questions(bank.BANK, cls.cards)
        cls.patterns = load_patterns(bank.BANK, cls.cards, bank.unique_object)

    def results(self, query, target):
        return [e.card["id"] for e, _ in
                bank.search_rows(query, self.cards, self.questions, {}, target)][:3]

    def test_scene_motion_with_and_without_slide_constraint(self):
        for phrase in ("I have one photo but no slideshow", "فقط یک عکس دارم و اسلایدی نباشه"):
            self.assertNotIn("ken-burns-effect", self.results(phrase, "edit"))
            self.assertIn("keyframe-animation", self.results(phrase, "video"))
        for phrase, target in [
            ("How can the flag flutter in a gust?", "cloth-simulation"),
            ("باد روی بادبان چه اثری دارد؟", "cloth-simulation"),
            ("How can the water splash against the boat?", "fluid-simulation"),
            ("پاشش آب بعد از برخورد با سنگ", "fluid-simulation"),
            ("The puppet needs to bend at the elbow", "2d-rigged-animation"),
            ("بال پروانه باز و بسته بشه", "2d-rigged-animation"),
            ("The lights react one after another", "procedural-animation"),
            ("چراغ‌ها یکی یکی روشن بشن", "procedural-animation"),
        ]:
            with self.subTest(phrase=phrase):
                self.assertEqual(self.results(phrase, "video")[0], target)
        self.assertNotIn("cloth-simulation", self.results("how to upload the flag image", "video"))
        self.assertIn("ken-burns-effect", self.results("animate one photo", "edit"))

    def test_art_after_file_operation_and_unrelated_questions(self):
        for phrase in ("After uploading this picture, glare on the label hides the name",
                       "بعد از آپلود عکس بازتاب روی بطری نمی ذاره نوشته رو ببینیم"):
            self.assertEqual(self.results(phrase, "video")[0], "reflective-product-lighting")
        for phrase in ("Where can I upload the first product image?", "چطوری اولین عکس محصول رو ذخیره کنم؟"):
            self.assertFalse(self.results(phrase, "board"))

    def test_audio_timing_is_not_a_request_for_silence(self):
        for phrase, target, key in [
            ("Can we hear the train before we see the city?", "edit", "j-cut"),
            ("صدای گوینده روی نمای بعد ادامه پیدا کنه", "edit", "l-cut"),
            ("Lower the music under her voice", "audio", "audio-ducking"),
            ("میخوام برجستگی دوخت با نور دیده بشه", "still", "grazing-light"),
            ("a dark background behind clear glass", "still", "dark-field-glass"),
        ]:
            with self.subTest(phrase=phrase):
                self.assertEqual(self.results(phrase, target)[0], key)

    def test_prohibited_choices_filtered_even_in_compact_output(self):
        data = run_tool("bank.py", "search", "reveal clue fixed camera, no focus change",
                        "--target", "video", "--json", "--limit", 3)
        row = json.loads(data.stdout)
        self.assertEqual(row["locks"], ["camera", "focus"])
        self.assertEqual(row["choices"][0]["id"], "reveal-by-occlusion")
        self.assertEqual(row["choices"][0]["check_source"], "video")
        self.assertNotIn("rack-focus", [t["id"] for t in row["choices"]])
        self.assertNotIn("audio-ducking", self.results("speech with no music", "audio"))
        self.assertNotIn("dolly-in", self.results("دوربین نباید حرکت کنه ولی سرنخ باید آشکار بشه", "video"))

    def test_menu_works_without_a_phrase_match_and_guards_the_original_locks(self):
        data = run_tool("bank.py", "search", "A locked camera catches a choice", "--target", "video",
                        "--menu", "--limit", 3)
        result = json.loads(data.stdout)
        self.assertNotIn("orbit-shot", sum(result["eligible"].values(), []))
        self.assertIn("locked-off-shot", sum(result["eligible"].values(), []))
        rejected = run_tool("bank.py", "search", "A locked camera catches a choice", "--target", "video",
                            "--consider", "orbit-shot")
        self.assertEqual(rejected.returncode, 2)
        selected = run_tool("bank.py", "search", "A guarded reply", "--target", "script",
                            "--consider", "subtext", "prop-business")
        self.assertEqual(json.loads(selected.stdout)["origin"], "assistant")
        self.assertEqual(len(json.loads(selected.stdout)["choices"]), 2)

    def test_dont_reverse_the_cut_or_alternate_required_simultaneous_views(self):
        self.assertNotIn("j-cut", self.results("Do not start the sound before the next image", "edit"))
        self.assertNotIn("cross-cutting", self.results("Can I show two takes side by side at the same time?", "edit"))
        self.assertNotIn("portrait-4-5", self.results("Fill a tall phone screen from top to bottom", "delivery"))

    def test_shared_composition_and_sound_direction(self):
        for phrase in ("Two people in one shared shot in the same frame", "دو نفر توی یک قاب با هم"):
            self.assertNotIn("split-screen", sum(bank.menu(self.cards, "board", phrase).values(), []))
        for phrase in ("We hear the sound of the next location before the cut",
                       "هنوز تصویر خانه را می بینیم و از صدای بعدی بفهمیم کجا می رویم"):
            ids = self.results(phrase, "edit")
            self.assertEqual(ids[0], "j-cut")
            self.assertNotIn("l-cut", ids)
        self.assertIn("l-cut", self.results("Her line continues over the next shot", "edit"))

    def test_every_book_reachable_and_each_pattern_uses_only_bound_facts(self):
        direct = {key for row in self.questions for key in row["choices"]}
        self.assertEqual({self.cards[k].book for k in direct}, set(self.books))
        for key in self.patterns:
            info = bind(self.patterns, key, {})
            values = {k: "specific-" + k for k in info["roles"]}
            result = bind(self.patterns, key, values)
            self.assertIn("specific-", result["check"])
            self.assertTrue(all(v in result["cue"] for v in values.values()))
            self.assertNotIn("{", result["cue"])
            with self.assertRaises(ValueError):
                bind(self.patterns, key, {"other": "stray prop"})

    def test_malformed_role_templates_fail_before_formatting(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            pattern = dict(self.patterns["side-light"], cue="{subject.name}")
            data = {"version": 1, "patterns": {"side-light": pattern}}
            (root/"shot-patterns.json").write_text(json.dumps(data))
            with self.assertRaisesRegex(ValueError, "simple named"):
                load_patterns(root/"bank", self.cards, bank.unique_object)

    def test_sequential_travel_then_hold_and_focus(self):
        shot = {"technique_ids": ["locked-off-shot", "truck-or-slide", "rack-focus"],
                "technique_reason": "Clear a foreground edge then settle for the focus transfer.",
                "technique_ranges_s": {"truck-or-slide": [2, 4], "locked-off-shot": [4, 6],
                                       "rack-focus": [4, 5]}}
        check_choices(shot, "slide then hold", [2, 6])
        with self.assertRaisesRegex(ValueError, "approved lock"):
            check_choices(dict(shot, locks=["camera"]), "", [2, 6])
        for bad in ([2, 4.1], [1, 3], [3, 3], [False, 3]):
            shot["technique_ranges_s"]["truck-or-slide"] = bad
            with self.assertRaises(ValueError):
                check_choices(shot, "", [2, 6])

    def test_model_index_archive_and_invalid_names(self):
        rows = list(profiles())
        self.assertEqual({r["id"] for r in rows if r["recovery_only"]}, {"nova-reel", "sora-archive"})
        self.assertEqual({r["id"] for r in rows},
                         {p.stem for p in (SKILL/"references/video-models").glob("*.md")})
        self.assertIn("controls", profile("veo"))
        self.assertNotIn("controls", profile("nova-reel"))
        with self.assertRaises(ValueError):
            profile("../video-models")


class ShotReview(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        shutil.copytree(EXAMPLES/"crescent", self.root/"cup")
        self.path = self.root/"cup/production.json"
        self.plan = json.loads(self.path.read_text(encoding="utf-8"))
        self.shot = self.plan["shots"][0]

    def save(self):
        self.path.write_text(json.dumps(self.plan, ensure_ascii=False), encoding="utf-8")

    def test_missing_or_conflicting_decision_rejected_before_output(self):
        output = self.root/"out.html"
        for ids in (["orbit-shot"], ["locked-off-shot"]*2, ["dynamic-lighting", "rack-focus"]):
            self.shot["technique_ids"] = ids
            self.save()
            with self.assertRaisesRegex(ValueError, "lock|duplicate"):
                assemble(self.path, output)
            self.assertFalse(output.exists())

    def test_reading_window_is_shot_specific_and_ends_on_the_cut(self):
        line = review(self.path)["shots"][0]
        self.assertEqual(line["planned_reading_room_s"], 0.75)
        self.assertIsNone(line["human_reads"])
        self.assertFalse(line["review_questions"])
        self.shot["story_beat"]["read_s"] = 1.1
        self.save()
        self.assertIn("short", review(self.path)["shots"][0]["review_questions"][0])
        self.shot["story_beat"]["payoff_s"] = 3
        self.save()
        with self.assertRaisesRegex(ValueError, "payoff"):
            review(self.path)

    def test_model_binding_keeps_operator_and_private_material_separate(self):
        tool = self.plan["tools"][self.shot["tool"]]
        binding = dict(profile="veo", version="practice", interface="example", checked_on="2026-12-11",
                       method="image-to-video", audio_mode="post", prompt_format="plain")
        tool["binding"] = binding
        self.save()
        data = review(self.path)["shots"][0]
        self.assertEqual([item["role"] for item in data["route"]["assign"]], ["first_frame"])
        self.assertNotIn(data["story_beat"]["question"], data["route"]["prompt"])
        for k, v in [("profile", "nova-reel"), ("method", "first-last"), ("audio_mode", "native"),
                     ("prompt_format", "timed"), ("checked_on", "2026-02-31")]:
            tool["binding"] = {**binding, k: v}
            self.save()
            with self.assertRaises(ValueError):
                review(self.path)

    def test_exclusive_provider_roles_and_missing_reason(self):
        from models import check_binding
        tool = {"slots": {"first_frame": "Start", "image_reference": "Look"},
                "exclusive_roles": [["first_frame", "image_reference"]]}
        with self.assertRaisesRegex(ValueError, "cannot combine"):
            check_binding(tool, self.shot, ["first_frame", "image_reference"])
        check_binding(tool, self.shot, ["first_frame"])
        del self.shot["technique_reason"]
        self.save()
        with self.assertRaisesRegex(ValueError, "technique choice"):
            review(self.path)

    def test_revision_and_denominator_guards(self):
        path = self.root/"reads.json"
        rev = review(self.path)["revision"]
        row = dict(shot_id="S01", medium="board", cohort="A", total=4, correct=2,
                   uncertain=1, next_change="Change one edge.")
        def use(*rows):
            path.write_text(json.dumps({"revision": rev, "reads": rows}))
            return review(self.path, path)["shots"][0]["human_reads"]
        valid = use(row, dict(row, medium="cut"))
        self.assertEqual(len(valid), 2)
        self.assertEqual(valid[0]["correct_fraction"], .5)
        self.assertEqual(valid[0]["other"], 1)
        for override in (dict(total=0), dict(total=True), dict(uncertain=3), dict(medium="prediction"),
                         dict(shot_id="S29"), dict(person="unsolicited name")):
            with self.assertRaises(ValueError):
                use(dict(row, **override))
        with self.assertRaises(ValueError):
            use(row, row)
        self.plan["cut_revision"] = "new take"
        self.save()
        with self.assertRaisesRegex(ValueError, "revision"):
            use(row)

    def test_attention_tracks_the_board_and_real_footage_stays_local(self):
        for name in ("rain", "tutorial", "music"):
            rows = review(EXAMPLES/name/"production.json")["shots"]
            self.assertEqual(rows[1]["join"]["out"], rows[0]["attention"]["next"])
            self.assertEqual(rows[1]["join"]["in"], rows[1]["attention"]["first"])
            if name == "tutorial":
                self.assertTrue(all("prompt" not in p["route"] for p in rows))
                self.assertTrue(rows[1]["review_questions"])


if __name__ == "__main__":
    unittest.main()
