"""Exercise actual instructions separately from the cross-package media checks."""
from datetime import date, timedelta
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "video-directing/scripts"
sys.path.insert(0, str(SKILL))
from test_workflow import project, letter, pendant
import bank
import directing
import models
import motion_study
import production
import workflow


class Revision(unittest.TestCase):
    def test_selected_branch_and_ordinary_cut(self):
        plan = project()
        first, second = letter(plan), pendant(plan)
        second.update(edit_range_s=[3, 6], join=dict(kind="cut", **{"from": "S01"}, note="New subject."))
        plan["delivery"]["duration_s"] = 6
        with tempfile.TemporaryDirectory() as name:
            folder = Path(name)
            item = folder / "test.json"
            item.write_text(json.dumps(plan), encoding="utf-8")
            (folder / "Pendant-input").write_bytes(b"fixture for planning")
            _, packets, _ = production.verified_plan(item, sid="S02")
            self.assertEqual(["S02"], [p["shot_id"] for p in packets])
            with self.assertRaisesRegex(ValueError, "Letter-input"):
                production.verified_plan(item)
            second["join"]["kind"] = "match-action"
            item.write_text(json.dumps(plan), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "Letter-input"):
                production.verified_plan(item, sid="S02")

    def test_manual_mode_is_not_a_known_model_escape(self):
        plan = project()
        letter(plan)
        tool = plan["tools"]["S01"]
        self.assertIsNone(models.mode_issue(tool))
        tool["label"] = "Google Veo 3"
        self.assertIn("binding", models.mode_issue(tool))
        tool["label"] = "Unlisted engine"
        tool["mode_confirmation"]["checked_on"] = (date.today() + timedelta(days=1)).isoformat()
        self.assertIn("future", models.mode_issue(tool))
        tool["binding"] = {"profile": "veo", "checked_on": "2000-01-01"}
        self.assertIn("both", models.mode_issue(tool))
        del tool["mode_confirmation"]
        self.assertIn("newer", models.mode_issue(tool))

    def test_a_pilot_member_ignores_ui_notes_but_not_action(self):
        plan = project()
        shot = letter(plan)
        with tempfile.TemporaryDirectory() as name:
            root = Path(name)
            (root / "Letter-input").write_bytes(b"sealed")
            original = workflow.member_key(plan, shot, root, {})
            shot["next"] = "Ask for the remaining sample."
            self.assertEqual(original, workflow.member_key(plan, shot, root, {}))
            shot["direction"]["beats"][0]["action"] = "She hides behind the door."
            self.assertNotEqual(original, workflow.member_key(plan, shot, root, {}))

    def test_analogy_has_an_operator_cue_and_a_test(self):
        plan = project()
        shot = letter(plan)
        shot["technique_ids"] = ["rider-counterbalance"]
        _, entries = bank.load_bank(bank.BANK)
        def packet():
            return production.shot_packet(shot, plan["tools"], plan["assets"], {}, plan["delivery"], entries)
        self.assertIn("rider-counterbalance", next(directing.direction_issues(packet())))
        shot["technique_effect"] = dict(id="rider-counterbalance", cue="Lean opposite the pull of the letter.",
                                        witness="The shoulder moves against the pull.")
        delivered = packet()
        self.assertEqual([], list(directing.direction_issues(delivered)))
        self.assertIn("Lean opposite", delivered["operator_text"])
        self.assertNotIn("The shoulder", delivered["operator_text"])
        shot["technique_effect"]["witness"] = ""
        self.assertIn("witness", next(directing.direction_issues(packet())))

    def test_intentional_flash_and_negative_language(self):
        shot = dict(direction=dict(camera="Do not orbit the subject.", light="Cool light from the window."),
                    locks=["camera", "exact_marks"], operator_text="Never replace the logo.", edit_range_s=[0, 3],
                    technique_ids=["reaction-shot"], story_beat=dict(payoff_s=2.95, read_s=.45))
        self.assertEqual(1, len(list(directing.direction_issues(shot))))
        shot["story_beat"]["short_hold_reason"] = "A flash of the name before the next full hold."
        self.assertEqual([], list(directing.direction_issues(shot)))

    def test_missing_transfer_detail_is_named_in_the_readout(self):
        shot = dict(operator_text="Keep three wolves and a crimson cape.", technique_ids=["tracking-shot"],
                    transfer={"required_phrases": ["left hand", "three wolves", "crimson cape"]})
        self.assertEqual(list(directing.direction_issues(shot)),
                         ["restore the protected phrase in the transfer prompt (left hand)"])
        shot["operator_text"] += " Reins in the left hand."
        self.assertEqual(list(directing.direction_issues(shot)), [])

    def test_check_contacts_without_suppressing_intentional_stretch(self):
        block = {"parts": {"rod": dict(shape="rod", keys=[[0,0,0,0,1,0,0], [2,0,0,0,2,0,0]])}}
        result = motion_study.measure(block, 3)
        self.assertTrue(result["rods"]["rod"]["check_length"])
        self.assertEqual([], result["issues"])
        block["motion_checks"] = dict(rigid=["rod"], contacts=[dict(part="rod", frames=[0, 2], max_drift=.01)])
        result = motion_study.measure(block, 3)
        self.assertEqual(2, len(result["issues"]))
        self.assertEqual("revise", result["status"])
        self.assertFalse(result["transfer_approved"])

    def test_empty_approvals_and_piped_unicode(self):
        path = ROOT / "examples/production-methods/tutorial/pending-edit.json"
        env = dict(os.environ, PYTHONIOENCODING="cp1252")
        out = subprocess.check_output([sys.executable, "-B", str(SKILL / "workflow.py"),
                                       str(path), "inspect"], env=env)
        rows = json.loads(out.decode("utf-8"))
        self.assertFalse(rows["assembly"]["ready"])
        self.assertEqual(len(rows["shots"]), 3)
        for row in rows["shots"]:
            self.assertTrue(row["observed"])
            self.assertFalse(row["current"])
            self.assertIn("برداشت موجود", row["next"])

    def test_failed_transfer_is_reviewable_only(self):
        path = ROOT / "examples/production-methods/decision-review/transfer.json"
        plan, packets, _ = production.verified_plan(path)
        row = workflow.report(plan, packets, path.parent)["shots"][0]
        self.assertIn("Stop the batch", row["next"])
        self.assertIn("1.25", row["next"])
        self.assertNotIn("second tip appears", packets[0]["operator_text"])
        with self.assertRaisesRegex(ValueError, "scope"):
            workflow.check(plan, packets, path.parent, "generate", "S01")

    def test_retrieval_by_intent(self):
        entries = bank.load_bank(bank.BANK)[1]
        questions = bank.load_questions(bank.BANK, entries)
        terms = bank.load_scope(bank.BANK.parent / "bank-scope.json", entries)
        for row in json.loads((ROOT / "tests/scene_cases.json").read_text(encoding="utf-8")):
            with self.subTest(text=row["text"]):
                hits = bank.search_rows(row["text"], entries, questions, terms, row["target"])
                self.assertIn(row["expected"], [e.card["id"] for e, _ in hits[:3]])

    def test_colloquial_locks_and_counterexamples(self):
        for phrase, rule in [
            ("دوربین تکون نخوره", "camera"), ("دوربین به هیچ وجه جابجا نشه", "camera"),
            ("دوربین رو ثابت نگه دار", "camera"), ("هیچ صدایی نمی‌خوام", "audio"),
            ("هیچ آهنگی نمی‌خوام", "music"), ("لوگو دست نخوره", "exact_marks"),
            ("هیچ پولی نمی‌خوام بدم", "free_only"), ("اسلایدی نشه", "no_slideshow"),
            ("فوکوس جابه‌جا نشه", "focus")
        ]:
            self.assertIn(rule, directing.locks_in(bank.scene_words(phrase)), phrase)
        for phrase in ("صدای بازیگر نباشه ولی باد باشه", "بدون صدای راوی با موسیقی"):
            self.assertNotIn("audio", directing.locks_in(bank.scene_words(phrase)))


if __name__ == "__main__":
    unittest.main()
