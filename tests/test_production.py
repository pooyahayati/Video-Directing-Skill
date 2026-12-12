"""Exercise the published handoff format through its file and HTML boundary."""
import copy
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import sys
import tempfile
import unittest

SKILL = Path(__file__).resolve().parents[1] / "video-directing"
sys.path.insert(0, str(SKILL / "scripts"))
from production import assemble


class Blocks(HTMLParser):
    def __init__(self):
        super().__init__()
        self.records = {}
        self.current = None

    def handle_starttag(self, tag, attrs):
        if tag == "pre":
            self.current = dict(attrs)["id"]
            self.records[self.current] = ""

    def handle_endtag(self, tag):
        if tag == "pre":
            self.current = None

    def handle_data(self, data):
        if self.current:
            self.records[self.current] += data


class ProductionTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.input = self.root / "plan.json"
        self.output = self.root / "handoff.html"
        doc = (SKILL / "references" / "production-record.md").read_text(encoding="utf-8")
        self.plan = json.loads(re.search(r"```json\n(.*?)\n```", doc, re.S)[1])
        self.shot = self.plan["shots"][0]
        self.tool = self.plan["tools"][self.shot["tool"]]

    def render(self):
        self.input.write_text(json.dumps(self.plan, ensure_ascii=False), encoding="utf-8")
        assemble(self.input, self.output)
        page = self.output.read_text(encoding="utf-8")
        parser = Blocks()
        parser.feed(page)
        return page, parser.records

    def add_input(self, key, role, content=None, suffix=".png", **extra):
        asset = {"request": "Use the reviewed source frame."}
        if content is not None:
            filename = key + suffix
            (self.root / filename).write_bytes(content)
            asset = {"file": filename}
        self.plan["assets"][key] = {**asset, **extra}
        self.shot["inputs"].append({"asset":key, "role":role, "purpose":"Preserve the visible mark."})

    def test_documented_example_exports_the_same_beats_in_prose_and_json(self):
        self.shot["title"] = "Read <the ring>"
        page, blocks = self.render()
        packet = json.loads(blocks["shot-1-json"])
        self.assertIn("Read &lt;the ring&gt;", page)
        self.assertEqual(blocks["shot-1-text"], packet["operator_text"])
        for beat in packet["direction"]["beats"]:
            self.assertIn(beat["action"], blocks["shot-1-text"])
        self.assertNotIn("0–0.5s", blocks["shot-1-text"])
        self.tool["timed_text"] = True
        self.assertIn("0–0.5s", self.render()[1]["shot-1-text"])
        self.assertIsNone(packet["source_range_s"])

    def test_start_only_accepts_check_stills_but_leaves_the_end_empty(self):
        self.shot["method"] = "image-to-video"
        self.tool["slots"] = {"first_frame":"Start", "last_frame":"End"}
        self.add_input("opening","first_frame",b"fixture")
        self.add_input("detail","check",b"fixture")
        page, blocks = self.render()
        packet = json.loads(blocks["shot-1-json"])
        self.assertEqual(packet["empty_slots"],["End"])
        self.assertIsNone(packet["resources"][1]["slot"])
        self.assertNotIn("detail.png",blocks["shot-1-text"])
        card = page.split('<details class="shot"', 1)[1]
        uploads, supporting = re.findall(r'<ul class="assets">(.*?)</ul>', card, re.S)
        self.assertIn("opening.png", uploads)
        self.assertNotIn("detail.png", uploads)
        self.assertIn("detail.png", supporting)
        self.assertLess(card.index('id="shot-1-text"'), card.index('<details class="direction"'))
        self.assertLess(card.index(self.shot["acceptance"]), card.index('<details class="direction"'))

    def test_endpoint_only_when_the_mode_accepts_it_and_the_edit_keeps_it(self):
        self.shot["method"] = "first-last"
        self.tool["slots"] = {"first_frame":"Start", "last_frame":"End"}
        self.add_input("opening","first_frame",b"fixture")
        self.add_input("landing","last_frame",b"fixture")
        self.shot["endpoint"] = {"at_s":3.25,"reason":"The seal must align with the following fixed card."}
        self.render()
        good = self.output.read_bytes()
        for at in (3.5, 5):
            self.shot["endpoint"]["at_s"] = at
            with self.assertRaisesRegex(ValueError,"kept"):
                self.render()
        self.assertEqual(self.output.read_bytes(),good)
        self.shot["endpoint"]["at_s"] = 3.25
        del self.tool["slots"]["last_frame"]
        with self.assertRaisesRegex(ValueError,"unsupported input role"):
            self.render()

    def test_cut_dependency_is_pending_until_a_real_take_is_reviewed(self):
        self.plan["delivery"]["duration_s"] = 6
        incoming = copy.deepcopy(self.shot)
        incoming.update(shot_id="S02",method="image-to-video",edit_range_s=[3,6],
                        join={"kind":"same-view","from":"S01","note":"Keep the actual outgoing composition."})
        self.plan["shots"].append(incoming)
        self.tool["slots"] = {"first_frame":"Start"}
        self.shot = incoming
        self.add_input("boundary","first_frame",from_shot="S01")
        page, _ = self.render()
        self.assertIn("Needed before this shot",page)
        self.plan["assets"]["boundary"] = {"file":"actual-cut.png","from_shot":"S01","source_time_s":3.46}
        (self.root / "actual-cut.png").write_bytes(b"fixture")
        with self.assertRaisesRegex(ValueError,"reviewed trim"):
            self.render()
        (self.root / "take.webm").write_bytes(b"fixture")
        self.plan["assets"]["returned"] = {"file":"take.webm","duration_s":5,"fps":24}
        self.plan["shots"][0].update(take="returned",source_range_s=[.5,3.5])
        self.render()
        self.plan["assets"]["boundary"]["source_time_s"] = 3.45
        with self.assertRaisesRegex(ValueError,"last included frame"):
            self.render()
        del self.plan["assets"]["boundary"]["source_time_s"]
        self.plan["assets"]["boundary"]["timeline_time_s"] = 3 - 1/24
        self.plan["delivery"]["fps"] = 24
        self.render()
        incoming["join"]["kind"] = "match-action"
        with self.assertRaisesRegex(ValueError,"new angle"):
            self.render()
        del self.plan["assets"]["boundary"]["from_shot"]
        self.render()

    def test_real_footage_gets_operator_instructions_and_an_observed_trim(self):
        self.add_input("recorded","source",b"fixture",duration_s=6,suffix=".mp4")
        for key in ("tool","generation_duration_s","direction","planned_source_range_s"):
            del self.shot[key]
        self.shot.update(method="footage",instruction="Cut on the actual filter change.",take="recorded",source_range_s=[1,4])
        _, blocks = self.render()
        self.assertEqual(blocks["shot-1-text"], self.shot["instruction"] + "\nSource trim, from 1 s up to but excluding 4 s.")
        self.assertIsNone(json.loads(blocks["shot-1-json"])["tool_profile"])
        self.shot["source_range_s"] = [5,8]
        with self.assertRaisesRegex(ValueError,"exceeds"):
            self.render()

    def test_bad_timing_missing_files_and_conflicting_outputs_fail_before_write(self):
        _, blocks = self.render()
        good = self.output.read_bytes()
        self.tool["lengths_s"] = [8]
        with self.assertRaisesRegex(ValueError,"unsupported raw"):
            self.render()
        self.tool["lengths_s"] = [5]
        self.shot["direction"]["beats"][1]["raw_s"][0] += .2
        with self.assertRaisesRegex(ValueError,"consecutive"):
            self.render()
        self.shot["direction"]["beats"][1]["raw_s"][0] -= .2
        for filename in ("missing.png","handoff.html","../elsewhere.png"):
            with self.subTest(filename=filename):
                self.plan["assets"]["input"] = {"file":filename}
                with self.assertRaisesRegex(ValueError,"missing, conflicting or outside"):
                    self.render()
        self.assertEqual(self.output.read_bytes(),good)

    def test_validate_bank_ids_and_protect_shared_asset_metadata(self):
        self.shot["technique_ids"] = ["unsupported-camera"]
        with self.assertRaisesRegex(ValueError, "unknown bank technique"):
            self.render()
        self.shot["technique_ids"] = ["locked-off-shot"]
        self.add_input("reference", "check", b"fixture")
        self.shot["inputs"][0]["file"] = "../replacement.png"
        with self.assertRaisesRegex(ValueError, "inventory"):
            self.render()

    def test_timed_keyframes_use_the_selected_mode_and_order(self):
        self.shot["method"] = "keyframes"
        self.tool["slots"] = {"keyframe": "Frames"}
        for key, at in (("dark", 0), ("warm", 2), ("lit", 5)):
            self.add_input(key, "keyframe", b"fixture")
            self.shot["inputs"][-1]["at_s"] = at
        packet = json.loads(self.render()[1]["shot-1-json"])
        self.assertEqual([r["at_s"] for r in packet["resources"]], [0,2,5])
        self.shot["inputs"][1]["at_s"] = 5
        with self.assertRaisesRegex(ValueError, "ascending"):
            self.render()

    def test_examples_are_portable_and_prose_uses_the_same_shot_record(self):
        root = SKILL.parent / "examples" / "production-methods"
        expectations = {
            "fiction": ["image-to-video", "edit", "first-last"],
            "animation": ["first-last", "image-to-video"],
            "music": ["text-to-video", "image-to-video", "edit"],
            "tutorial": ["footage", "capture", "footage"],
            "fiction/revision": ["image-to-video", "first-last"],
        }
        for name, methods in expectations.items():
            folder = root / name
            source = folder / "production.json"
            record = json.loads(source.read_text(encoding="utf-8-sig"))
            self.assertEqual([s["method"] for s in record["shots"]], methods)
            self.assertTrue((folder / record["storyboard_file"]).is_file())
            assemble(source, self.output)
            shipped, rebuilt = Blocks(), Blocks()
            shipped.feed((folder / "production.html").read_text(encoding="utf-8"))
            rebuilt.feed(self.output.read_text(encoding="utf-8"))
            self.assertEqual(rebuilt.records, shipped.records, name)
            for index, shot in enumerate(record["shots"], 1):
                packet = json.loads(rebuilt.records[f"shot-{index}-json"])
                self.assertEqual(packet["operator_text"], rebuilt.records[f"shot-{index}-text"])
                self.assertEqual(packet["shot_id"], shot["shot_id"])
                if name == "music" and index == 1:
                    self.assertIn("truck-or-slide", packet["technique_ids"])
                    self.assertIn("near rim", packet["operator_text"])
                if name == "fiction/revision" and index == 2:
                    self.assertEqual(packet["join"]["kind"], "match-action")
                    start = next(r for r in packet["resources"] if r["role"] == "first_frame")
                    self.assertIn("request", start)
                    self.assertNotIn("from_shot", start)
                if name == "tutorial":
                    self.assertIsNotNone(packet["source_range_s"])
                    self.assertIsNone(packet["tool_profile"])
