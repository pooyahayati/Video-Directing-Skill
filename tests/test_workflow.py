"""Fictional beginner requests. Use tiny files only to exercise slot and revision checks."""
import json
from pathlib import Path
import sys
import tempfile
from datetime import date
from unittest.mock import patch
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "video-directing/scripts"))
import bank
import production
import workflow


def request():
    return {"state": "approved", "evidence": "Simulated local fixture, scoped test only"}


def project():
    return {"kind": "shot_handoff", "version": 1, "title": "The handoff",
            "delivery": {"size": "1080x1920", "fps": 24, "duration_s": 3, "aspect_ratio": "9:16"},
            "assets": {}, "tools": {}, "shots": [],
            "workflow": {"scope": "preview", "decisions": {n: request() for n in workflow.STAGES},
                         "allow": {"preview": request()}}}


def shot(plan, name, method, slot, kind, why, camera, light, action, acceptance, techniques):
    """Use a fictional tool contract. No claim about a provider or the contents of a file."""
    sid = "S%02d" % (len(plan["shots"]) + 1)
    aid = name + "-input"
    plan["assets"][aid] = dict(asset_role=kind, file=aid, for_shot=sid)
    plan["tools"][sid] = dict(label="Fixture", settings="Vertical, silent", source="Local test mode",
                              slots={slot: "Primary"}, lengths_s=[3, 4], execution="local", cost="free")
    plan["tools"][sid]["mode_confirmation"] = dict(
        interface="Unit test", version="1", checked_on=date.today().isoformat(), evidence="Fixture only.")
    row = dict(shot_id=sid, title=name, sequence_id="A", sequence_title="Test", method=method,
               method_reason=why, edit_range_s=[0, 3], tool=sid, generation_duration_s=3,
               planned_source_range_s=[0, 3], direction=dict(camera=camera, light=light,
               beats=[dict(raw_s=[0, 3], action=action)]), technique_ids=techniques,
               acceptance=acceptance, audio="Silent", audio_mode="silent",
               inputs=[dict(asset=aid, role=slot, purpose=why)], next="Review " + name,
               join=dict(kind="independent", note="Open on the stimulus."))
    plan["shots"].append(row)
    return row


def chase(p):
    row = shot(p, "Chase", "video-edit", "video_input", "motion",
               "Resolve the overlapping paths before changing the rider's appearance.",
               "Match the near hoof at snow height and rise past the cape after impact.",
               "Hold a cool rim behind the silhouettes. Keep snow free of gold.",
               "The hoof compresses snow. As the cape clears, reveal three separate pursuers.",
               "The print stays planted and the three wolves remain distinct.", ["tracking-shot"])
    row.update(visible={"pack": "three"}, transfer=dict(
        preserve="Contact, lane order and camera timing.", change="Final costume and surface only.",
        contact="Hoof compresses snow.", occlusion="Cape crosses the pack.",
        exit="Three wolves separate.", pilot_group="chase"))
    row["inputs"].append(dict(asset="goal", role="check", purpose="Match the pose at contact."))
    p["assets"]["Chase-input"]["duration_s"] = 3
    p["assets"]["goal"] = dict(asset_role="target", file="target", for_shot="S01")
    p["continuity"] = {"trail": {"value": "gold", "range_s": [8, 25]},
                       "pack": {"value": "three", "required_in": ["S01"]}}
    p["delivery"]["duration_s"] = 36
    row["edit_range_s"] = [2, 5]
    p["timeline_scope"] = "partial"
    return row


def pendant(p):
    row = shot(p, "Pendant", "image-to-video", "first_frame", "target",
               "Only the front is known. Move the reflection across a fixed product.",
               "Locked camera on the front engraving.", "Sweep a narrow soft reflection along the bevel.",
               "Keep the chain still. Stop the glint just short of the letters.",
               "The hallmark is unchanged and remains readable.", ["reflective-product-lighting"])
    row["locks"] = ["camera"]
    row["technique_reason"] = "Hold the original letter shapes throughout the traveling reflection."
    return row


def letter(p):
    return shot(p, "Letter", "reference-to-video", "image_reference", "character",
                "One matching portrait protects the reader's identity.",
                "Hold the face and fingertips through the turn.", "Keep window light on the near eye.",
                "Her eyes stop on the name. The fold stalls, then she closes the letter on an exhale.",
                "On mute the interrupted gesture reads. Same face on exit.", ["reaction-shot"])


class Workflow(unittest.TestCase):
    def setUp(self):
        work = tempfile.TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.root = Path(work.name)
        self.path = self.root / "production.json"
        self.p = project()
        self.w = self.p["workflow"]
        # These fixtures contain names as bytes. Real decoding is exercised in pair_check.py.
        probe = patch("workflow.check_inputs")
        self.addCleanup(probe.stop)
        probe.start()

    def verify(self):
        for asset in self.p["assets"].values():
            path = self.root / asset["file"]
            if not path.exists():
                path.write_bytes(path.name.encode())
        for row in self.p["shots"]:
            if "board" in self.w["decisions"]:
                self.w["decisions"]["board"].setdefault("board_keys", {}).setdefault(
                    row["shot_id"], workflow.board_key(self.p, row, self.root, {}))
            for op in ("generate", "pilot"):
                if op in self.w["allow"]:
                    self.w["allow"][op].setdefault("input_keys", {}).setdefault(
                        row["shot_id"], workflow.fingerprint(self.p, row, self.root, {}))
        self.path.write_text(json.dumps(self.p))
        return production.verified_plan(self.path)[1]

    def run_step(self, action):
        return workflow.check(self.p, self.verify(), self.root, action, "S01")

    def test_from_early_hold_to_specific_action(self):
        self.w["allow"]["design"] = request()
        self.w["decisions"]["concept"]["state"] = "pending"
        with self.assertRaisesRegex(ValueError, "concept"):
            workflow.authorize(self.p, "design")
        self.w["decisions"]["concept"]["state"] = "delegated"
        workflow.authorize(self.p, "design")
        self.w["allow"]["board"] = request()
        self.w["decisions"]["environment"] = {"state": "pending"}
        with self.assertRaisesRegex(ValueError, "environment"):
            workflow.authorize(self.p, "board")

    def test_chase_continuity_and_conditional_guides(self):
        s = chase(self.p)
        self.run_step("preview")
        self.p["assets"]["goal"]["visible"] = {"trail": "gold"}
        with self.assertRaisesRegex(ValueError, "window"):
            self.verify()
        self.p["assets"]["goal"].pop("visible")
        s["visible"]["pack"] = "four"
        with self.assertRaisesRegex(ValueError, "pack"):
            self.verify()
        s["visible"]["pack"] = "three"
        self.p["assets"]["guide"] = dict(file="guide", asset_role="control", channel="depth",
                                          alignment="72 frames at 24, same crop, white is near.")
        s["inputs"].append(dict(asset="guide", role="depth", purpose="Separate the riders."))
        with self.assertRaisesRegex(ValueError, "unsupported input"):
            self.verify()
        self.p["tools"]["S01"]["slots"]["depth"] = "Depth input"
        self.run_step("preview")
        self.p["assets"]["guide"]["channel"] = "pose"
        with self.assertRaisesRegex(ValueError, "mismatched"):
            self.verify()

    def test_movement_to_target_to_pilot_and_revision(self):
        row = chase(self.p)
        with self.assertRaisesRegex(ValueError, "scope"):
            self.run_step("generate")
        self.w["scope"] = "film"
        self.w["allow"].update(pilot=request(), generate=request())
        with self.assertRaisesRegex(ValueError, "preview"):
            self.run_step("pilot")
        keys = workflow.report(self.p, self.verify(), self.root)["shots"][0]
        self.w["previews"] = {"S01": dict(request(), input_key=keys["input_key"])}
        self.run_step("pilot")
        with self.assertRaisesRegex(ValueError, "pilot"):
            self.run_step("generate")
        self.p["assets"]["test"] = dict(file="test", asset_role="pilot")
        pilot = dict(request(), asset="test", shot_id="S01")
        self.w["pilots"] = {"chase": pilot}
        pilot["pilot_key"] = workflow.report(self.p, self.verify(), self.root)["shots"][0]["pilot_key"]
        self.run_step("generate")
        pilot["state"] = "rejected"
        with self.assertRaisesRegex(ValueError, "pilot"):
            self.run_step("generate")
        pilot["state"] = "approved"
        (self.root / "test").write_bytes(b"other take")
        with self.assertRaisesRegex(ValueError, "pilot"):
            self.run_step("generate")
        row["direction"]["camera"] = "Track from the opposite side."
        with self.assertRaisesRegex(ValueError, "inputs changed|current inputs"):
            self.run_step("pilot")

    def test_pendant_one_photo_and_no_paid_upload_without_scope(self):
        row = pendant(self.p)
        self.w["scope"] = "film"
        self.w["allow"]["generate"] = request()
        tool = self.p["tools"]["S01"]
        tool.update(execution="hosted", cost="paid")
        self.w["offline"] = False
        for perm in ("upload", "spend"):
            with self.assertRaisesRegex(ValueError, perm):
                self.run_step("generate")
            key = workflow.fingerprint(self.p, row, self.root, {})
            self.w["allow"][perm] = dict(request(), input_keys={"S01": key})
        self.run_step("generate")
        self.assertEqual(len(row["inputs"]), 1)
        self.assertNotIn("last_frame", tool["slots"])
        row["direction"]["camera"] = "Hold the frontal view much closer."
        with self.assertRaisesRegex(ValueError, "current inputs"):
            self.run_step("generate")
        self.w["allow"]["upload"]["shots"] = ["S02"]
        with self.assertRaisesRegex(ValueError, "does not cover"):
            self.run_step("generate")

    def test_preserve_exact_marks_and_free_only(self):
        from directing import locks_in
        self.assertIn("exact_marks", locks_in(bank.scene_words("حکاکی عوض نشه")))
        self.assertIn("free_only", locks_in(bank.scene_words("از ابزار پولی استفاده نکن")))
        s = pendant(self.p)
        s["locks"] = ["camera", "free_only", "exact_marks"]
        with self.assertRaisesRegex(ValueError, "mark"):
            self.verify()
        s["mark_protection"] = "Hold the real engraving over the traveling light and compare every frame."
        self.verify()
        self.p["tools"]["S01"]["cost"] = "paid"
        with self.assertRaisesRegex(ValueError, "free_only"):
            self.verify()

    def test_single_identity_not_a_sheet_or_proxy(self):
        letter(self.p)
        self.assertIn("fold stalls", self.verify()[0]["operator_text"])
        view = self.p["assets"]["Letter-input"]
        view["contact_sheet"] = True
        with self.assertRaisesRegex(ValueError, "matching reference"):
            self.verify()
        view.update(asset_role="proxy", contact_sheet=False)
        with self.assertRaisesRegex(ValueError, "temporary"):
            self.verify()

    def test_rehearsal_only_and_exact_track_frame_count(self):
        import blockout
        chase(self.p)
        self.w.update(path="rehearsal", decisions={"framing": request()})
        self.run_step("preview")
        with self.assertRaises(ValueError):
            self.run_step("generate")
        keys = [[0, 0, 2, 0], [2, 6, 2, 0]]
        self.assertEqual(list(blockout.parse_track(keys, 3, 4))[-1], (4, [6, 2, 0]))
        self.assertEqual(list(blockout.parse_track(keys, 3, 4))[1][1][0], 3)
        with self.assertRaises(ValueError):
            list(blockout.parse_track(keys[::-1], 3, 4))

    def test_hold_identity_drift_outside_transfer(self):
        row = letter(self.p)
        row["pilot_group"] = "letter"
        self.w.update(scope="film", pilots={"letter": {"state": "rejected"}})
        self.w["allow"]["generate"] = request()
        with self.assertRaisesRegex(ValueError, "letter pilot"):
            self.run_step("generate")

    def test_store_pilot_with_portable_project(self):
        from zipfile import ZipFile
        chase(self.p)
        self.p["assets"]["test"] = dict(file="test", asset_role="pilot")
        self.w["pilots"] = {"chase": dict(request(), asset="test", shot_id="S01")}
        self.verify()
        dest = self.root / "trial.zip"
        production.assemble(self.path, self.root / "trial.html", dest)
        with ZipFile(dest) as bundle:
            self.assertEqual(bundle.read("test"), b"test")
            self.assertIn("test", json.loads(bundle.read("production.json"))["assets"])

    def test_search_uses_contact_acting_and_camera_locks(self):
        _, entries = bank.load_bank(bank.BANK)
        questions = bank.load_questions(bank.BANK, entries)
        for query, answer in [("The rider looks stiff", "rider-counterbalance"),
                              ("پاهای اسب موقع تاخت روی زمین لیز می‌خوره", "gallop-flight"),
                              ("بازیگر چطور بغضش رو پنهان کنه", "withheld-response"),
                              ("How do I rise from the ground to reveal a chase?", "low-rise-reveal")]:
            results = bank.search_rows(query, entries, questions, {}, "video")
            self.assertIn(answer, [row.card["id"] for row, _ in results[:3]])
        results = bank.search_rows("Locked camera, show the chase from the ground", entries, questions, {}, "video")
        self.assertNotIn("low-rise-reveal", [row.card["id"] for row, _ in results])
