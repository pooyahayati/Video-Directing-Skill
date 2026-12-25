"""Link real takes, timed animation choices and a writable direct cut."""
from pathlib import Path
import json
import shutil
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "video-directing/scripts"))
import film
import workflow
import production
import review


class LocalFilmTests(unittest.TestCase):
    def setUp(self):
        work = tempfile.TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.root = Path(work.name) / "my film"
        shutil.copytree(ROOT / "examples/production-methods/tutorial", self.root)
        self.path = self.root / "production.json"
        self.plan = json.loads(self.path.read_text(encoding="utf-8-sig"))
        self.plan["delivery"]["fps"] = 24

    def save(self):
        self.path.write_text(json.dumps(self.plan), encoding="utf-8")
        return self.path

    def animation(self):
        # A proposed scene has no reviewed take or generator slots.
        for key in ("storyboard_plan", "storyboard_file"):
            self.plan.pop(key, None)
        self.plan["delivery"]["duration_s"] = 2
        shot = dict(shot_id="S01", title="The wheel", sequence_id="A", sequence_title="Clay",
                    method="animation", method_reason="Drive wheel and slip on one clock.",
                    instruction="Make the rim flex when the tool touches the turning clay.",
                    inputs=[], edit_range_s=[0, 2], audio="Silent", audio_mode="silent",
                    join={"kind": "independent", "note": "Begin on the turning rim."},
                    technique_ids=["dynamic-lighting"], acceptance="The reflected streak bends at contact.",
                    next="Render the contact.", performance={
                        "engine": "Canvas", "subject": "Rim <left>", "cue_s": 1.3,
                        "trigger": "The tool touches the rim.", "response": "Clay bows inward.",
                        "light": "Break the white streak at the bend.", "camera": "Hold level with the wheel."})
        self.plan["shots"] = [shot]
        return shot

    def test_animation_reaches_the_operator_and_review_without_a_model(self):
        shot = self.animation()
        dest = self.root / "scene.html"
        production.assemble(self.save(), dest)
        html = dest.read_text(encoding="utf-8")
        self.assertIn("Rim &lt;left&gt;", html)
        self.assertIn("Clay bows inward.", html)
        self.assertNotIn("Rim <left>", html)
        self.assertEqual(review.review(self.path)["shots"][0]["route"]["performance"], shot["performance"])
        with self.assertRaisesRegex(ValueError, "inspect the take"):
            film.cut_list(self.path, "silent")

    def test_timing_and_performance_are_required(self):
        for key, value in [("cue_s", 2), ("cue_s", True), ("cue_s", -0.5), ("light", " "),
                           ("camera", ""), ("response", "The tool touches the rim.")]:
            with self.subTest(key=key):
                self.animation()["performance"][key] = value
                with self.assertRaises(ValueError):
                    production.verified_plan(self.save())

    def test_cannot_invent_generation_controls_for_code(self):
        self.animation()["generation_duration_s"] = 8
        with self.assertRaisesRegex(ValueError, "generator settings"):
            production.verified_plan(self.save())

    def approve_fixture(self):
        ok = {"state": "approved", "evidence": "Simulated decision for this local test"}
        self.plan["workflow"] = {"scope": "film", "decisions": dict.fromkeys(workflow.STAGES, ok),
                                 "allow": {"assemble": dict(ok, sound="silent")}}
        self.plan["workflow"]["decisions"]["board"] = dict(ok, board_keys={
            s["shot_id"]: workflow.board_key(self.plan, s, self.root, {}) for s in self.plan["shots"]})
        for shot in self.plan["shots"]:
            self.plan["assets"][shot["take"]]["asset_role"] = "final_take"
            shot["take_review"]["verdict"] = "accepted"
            shot["take_review"]["review_key"] = workflow.fingerprint(self.plan, shot, self.root, {}, True)

    def test_old_plan_can_be_read_but_not_silently_finished(self):
        production.verified_plan(self.save())
        with self.assertRaisesRegex(ValueError, "scope"):
            film.cut_list(self.path, "silent")

    def test_bad_release_cannot_pass_as_observed(self):
        from copy import deepcopy
        self.approve_fixture()
        baseline = deepcopy(self.plan)
        for label in ("pending", "preview", "temporary", "rejected", "revise", "new criteria", "reworded",
                      "different sound", "board changed", "limited", "no evidence", "changed source", "alias"):
            self.plan = deepcopy(baseline)
            w = self.plan["workflow"]
            shot = self.plan["shots"][0]
            asset = self.plan["assets"][shot["take"]]
            if label == "pending":
                w["decisions"]["board"] = {"state": "pending"}
            elif label == "preview":
                w["scope"] = "preview"
            elif label == "temporary":
                asset["asset_role"] = "motion"
            elif label in {"rejected", "revise"}:
                shot["take_review"]["verdict"] = label
                shot["take_review"]["review_key"] = workflow.fingerprint(self.plan, shot, self.root, {}, True)
            elif label == "new criteria":
                shot["acceptance"] = "A gold key must appear in frame."
            elif label == "reworded":
                shot["take_review"]["observation"] = "Rejected. The action is missing."
            elif label == "different sound":
                w["allow"]["assemble"]["sound"] = "mix"
            elif label == "board changed":
                w["board_revision"] = "v2"
            elif label == "limited":
                w["allow"]["assemble"]["shots"] = ["S01"]
            elif label == "no evidence":
                w["allow"]["assemble"]["evidence"] = ""
            elif label == "changed source":
                asset["allowed_for_final"] = False
            elif label == "alias":
                self.plan["assets"]["standin"] = dict(asset, asset_role="motion")
            with self.subTest(label=label), self.assertRaises(ValueError):
                film.cut_list(self.save(), "silent")

    def test_reviewed_real_takes_and_evidence_translate_to_edit_time(self):
        self.approve_fixture()
        result = film.cut_list(self.save(), "silent")
        self.assertEqual([s["frames"] for s in result["shots"]], [[0, 66], [66, 126], [126, 192]])
        self.assertEqual(result["shots"][0]["source_range_s"], [0.75, 3.5])
        self.assertAlmostEqual(result["shots"][0]["inspect_s"][0], 2.15)
        self.assertEqual(result["shots"][2]["sha256"], self.plan["shots"][2]["take_review"]["sha256"])

    def test_no_partial_or_stale_export(self):
        self.plan["timeline_scope"] = "partial"
        with self.assertRaisesRegex(ValueError, "full timeline"):
            film.cut_list(self.save(), "silent")
        self.plan["timeline_scope"] = "full"
        with (self.root / "takes/recovery.mp4").open("ab") as out:
            out.write(b"changed")
        with self.assertRaisesRegex(ValueError, "inspect the take"):
            film.cut_list(self.save(), "silent")

    def test_no_slides_decision_survives_the_handoff(self):
        shot = self.animation()
        shot.update(locks=["no_slideshow"], technique_ids=["ken-burns-effect"],
                    technique_reason="A still pan cannot carry the rim action.")
        with self.assertRaisesRegex(ValueError, "approved lock"):
            production.verified_plan(self.save())
        shot["technique_ids"] = ["procedural-animation"]
        self.assertEqual(production.verified_plan(self.save())[1][0]["locks"], ["no_slideshow"])

    def test_evidence_has_to_cover_the_performance(self):
        original = self.plan["shots"][0]
        shot = self.animation()
        shot.update(take=original["take"], take_review=original["take_review"],
                    source_range_s=original["source_range_s"], edit_range_s=original["edit_range_s"])
        self.plan["delivery"]["duration_s"] = shot["edit_range_s"][1]
        with self.assertRaisesRegex(ValueError, "inspect the performance cue"):
            film.cut_list(self.save(), "silent")

    def test_camera_note_applies_to_local_animation(self):
        shot = self.animation()
        shot["performance"]["camera"] = "Locked camera on the clay."
        shot["technique_ids"] = ["orbit-shot"]
        with self.assertRaisesRegex(ValueError, "camera instruction"):
            production.verified_plan(self.save())

    def test_export_respects_deliberate_silence(self):
        for mode in ("original", "mix"):
            with self.assertRaisesRegex(ValueError, "approved plan is silent"):
                film.cut_list(self.save(), mode)

    def test_cut_has_to_land_on_a_frame(self):
        self.plan["delivery"]["fps"] = 25
        with self.assertRaisesRegex(ValueError, "frame boundary"):
            film.cut_list(self.save(), "silent")


if __name__ == "__main__":
    unittest.main()
