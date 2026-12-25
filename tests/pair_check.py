"""Exercise both unpacked skills offline. All decisions below apply only to temporary test files."""
import argparse
import copy
import json
from pathlib import Path
import shutil
import sys
import tempfile

cli = argparse.ArgumentParser(description=__doc__)
cli.add_argument("director", type=Path, help="folder containing video-directing/SKILL.md, or the skill itself")
cli.add_argument("library", type=Path, help="video-library-skills folder or repository root")
cli.add_argument("--observe", action="store_true", help="also report results on previous versions")
cli.add_argument("--output", type=Path)
args = cli.parse_args()
repo = Path(__file__).resolve().parents[1]
ds = args.director.resolve()
ls = args.library.resolve()
if not (ds / "SKILL.md").is_file():
    ds /= "video-directing"
if not (ls / "SKILL.md").is_file():
    ls /= "skills/video-library-skills"
sys.path[:0] = [str(ds / "scripts"), str(ls / "scripts")]
import film
import library
import local_media
import planning
import production
import review
import storyboard
import workflow

assert Path(workflow.__file__).parent == ds / "scripts"
assert Path(local_media.__file__).parent == ls / "scripts"
outcomes = {}
notes = {}


def prove(name, truth):
    outcomes[name] = bool(truth)


def rejected(name, callback, contains):
    try:
        callback()
    except ValueError as exc:
        notes[name] = str(exc)
        prove(name, contains.lower() in str(exc).lower())
    else:
        prove(name, False)


def decision(**kwargs):
    return dict(state="approved", evidence="Simulated for this isolated test only", **kwargs)


def write(path, obj):
    path.write_text(json.dumps(obj, ensure_ascii=False), encoding="utf-8")


def setup(plan):
    plan["workflow"] = dict(scope="film", board_revision="v1",
                            decisions={k: decision() for k in workflow.STAGES},
                            allow=dict(assemble=decision(sound="silent")))
    return plan["workflow"]


def approve(plan, root, actions=()):
    # Reproduce an explicit simulated approval using the version's own inspection format.
    w = plan["workflow"]
    shots = plan["shots"]
    if hasattr(workflow, "board_key"):
        w["decisions"]["board"]["board_keys"] = {
            s["shot_id"]: workflow.board_key(plan, s, root, {}) for s in shots}
    for op in actions:
        w["allow"][op] = decision(input_keys={
            s["shot_id"]: workflow.fingerprint(plan, s, root, {}) for s in shots})


def accept(plan, root):
    for s in plan["shots"]:
        if s.get("take"):
            s["take_review"]["verdict"] = "accepted"
            plan["assets"][s["take"]]["asset_role"] = "final_take"
    for s in plan["shots"]:
        if s.get("take"):
            s["take_review"]["review_key"] = workflow.fingerprint(plan, s, root, {}, True)


def run(root):
    shutil.copytree(repo / "examples/production-methods/tutorial", root)
    path, cut = root / "production.json", root / "cut.json"
    # Start with a read-only beginner request. The simulated reply is scoped to this copy.
    sample = root / "pending-edit.json"
    held = json.loads(sample.read_text(encoding="utf-8-sig"))
    rejected("tutorial.wait_first", lambda: film.cut_list(sample, "silent"), "scope")
    held["workflow"].update(scope="film", decisions={"edit": decision()},
                            allow={"assemble": decision(sound="silent")})
    accept(held, root)
    write(sample, held)
    prove("tutorial.resume_edit", film.cut_list(sample, "silent")["frames"] == 192)
    plan = json.loads(path.read_text(encoding="utf-8-sig"))
    plan["delivery"]["fps"] = 24
    setup(plan)
    approve(plan, root)
    accept(plan, root)
    write(path, plan)
    write(cut, film.cut_list(path, "silent"))
    baseline = local_media.assemble(cut, root / "movie.mp4")
    prove("tutorial.silent_192", baseline["frames"] == 192 and baseline["audio_peak_dbfs"] is None)
    board_path = root / plan["storyboard_plan"]
    page = root / plan["storyboard_file"]
    board = json.loads(board_path.read_text(encoding="utf-8-sig"))
    old = review.review(path)["revision"]
    a, b = [root / row["panels"][0]["file"] for row in board["shots"][:2]]
    original = a.read_bytes()
    shutil.copyfile(b, a)
    page.write_text(storyboard.compose(board_path), encoding="utf-8")
    rejected("tutorial.panel_after_handoff", lambda: local_media.read_cut(cut), "reviewed evidence")
    prove("tutorial.audience_revision", review.review(path)["revision"] != old)
    rejected("tutorial.rebuilt_panel", lambda: film.cut_list(path, "silent"), "board")
    a.write_bytes(original)
    page.write_text(storyboard.compose(board_path), encoding="utf-8")
    conflict = copy.deepcopy(plan)
    conflict["continuity"] = {"books": {"value": "two", "required_in": ["S02"]}}
    conflict["shots"][1]["visible"] = {"books": "two"}
    conflict["assets"]["pickup"]["visible"] = {"books": "four"}
    conflict["shots"][2]["inputs"] = copy.deepcopy(conflict["shots"][1]["inputs"])
    accept(conflict, root)
    write(path, conflict)
    rejected("tutorial.contradictory_take", lambda: film.cut_list(path, "silent"), "books")
    rushed = copy.deepcopy(plan)
    rushed["shots"][0]["story_beat"].update(read_s=1, payoff_s=2.74)
    write(path, rushed)
    production.assemble(path, root / "short.html")
    prove("tutorial.reading_window", "data-notice=\"reading\"" in (root / "short.html").read_text(encoding="utf-8"))

    p = copy.deepcopy(plan)
    p["shots"][0]["locks"] = ["audio"]
    for shot in p["shots"][1:]:
        shot.update(audio_mode="post", audio="Ambient sound after the silent opening.")
    for quiet in [False, True]:
        mix = root / f"noise-{quiet}.wav"
        filters = ["-af", "volume=0:enable='lt(t,2.85)'"] if quiet else []
        local_media.ff("-f", "lavfi", "-i", "anoisesrc=color=pink:duration=8:sample_rate=48000:seed=9",
                       *filters, str(mix))
        p["workflow"]["allow"]["assemble"].update(sound="mix", mix_sha256=workflow.file_hash(mix))
        approve(p, root)
        accept(p, root)
        write(path, p)
        write(cut, film.cut_list(path, "mix"))
        dest = root / f"mixed-{quiet}.mp4"
        if quiet:
            prove("tutorial.valid_mix", local_media.assemble(cut, dest, mix)["frames"] == 192)
        else:
            rejected("tutorial.mute_violation", lambda: local_media.assemble(cut, dest, mix), "S01")

    def packets():
        write(path, p)
        return production.verified_plan(path)[1]

    def gate(sid="S01", op="generate"):
        return workflow.check(p, packets(), root, op, sid)

    source = root / "movie.mp4"
    still = root / "first.png"
    local_media.ff("-i", str(source), "-frames:v", "1", str(still))
    tool = dict(label="Local test", settings="One reference", source="Local fixture mode",
                slots={"first_frame": "Start", "image_reference": "Look", "video_input": "Motion"},
                lengths_s=[3], execution="local", cost="free",
                mode_confirmation={"interface": "Synthetic local fixture", "version": "1",
                                   "checked_on": __import__("datetime").date.today().isoformat(),
                                   "evidence": "Verified fixture controls for this case only."})
    s = dict(shot_id="S01", title="Reveal", sequence_id="A", sequence_title="Test",
             method="image-to-video", method_reason="One known frontal view.", edit_range_s=[0, 3],
             tool="fixture", generation_duration_s=3, planned_source_range_s=[0, 3],
             direction=dict(camera="Hold the front face in a fixed frame.",
                            light="Sweep a white strip across the left bevel.",
                            beats=[dict(raw_s=[0, 3], action="A glint reaches the hallmark and stops.")]),
             technique_ids=["reflective-product-lighting"], locks=["camera", "exact_marks"],
             mark_protection="Retain the original plate. Mask and inspect every engraved letter.",
             technique_reason="Move the highlight across the metal while the letters stay dark.",
             acceptance="The engraving remains legible.", audio="Silent", audio_mode="silent",
             inputs=[dict(asset="front", role="first_frame", purpose="Keep the original silhouette.")],
             next="Review one take", join=dict(kind="independent", note="Open on contact."))
    p = dict(kind="shot_handoff", version=1, title="Local scenarios", delivery=dict(
        size="640x360", aspect_ratio="16:9", duration_s=3, fps=24), shots=[s],
        assets={"front": dict(file=still.name, asset_role="target")}, tools={"fixture": tool})
    w = setup(p)
    approve(p, root, ["generate"])
    prove("pendant.valid", gate()["shots"] == ["S01"])
    w["board_revision"] = "v2"
    rejected("pendant.changed_board", gate, "board")
    w["board_revision"] = "v1"
    clean = copy.deepcopy(p)
    s["direction"]["camera"] = "Orbit behind the necklace and reveal the back."
    approve(p, root, ["generate"])
    rejected("pendant.fixed_camera", gate, "camera")
    p = copy.deepcopy(clean)
    p["shots"][0]["direction"]["beats"][0]["action"] = "Replace the original hallmark with a new engraving."
    approve(p, root, ["generate"])
    rejected("pendant.hallmark", gate, "mark")
    p = copy.deepcopy(clean)
    p["shots"][0]["technique_ids"] = ["gallop-flight"]
    approve(p, root, ["generate"])
    rejected("pendant.unrelated_technique", gate, "gallop")
    for key, value, reason in [("contact_sheet", True, "sheet"), ("file", source.name, "image")]:
        p = copy.deepcopy(clean)
        p["assets"]["front"][key] = value
        approve(p, root, ["generate"])
        rejected("pendant." + key, gate, reason)
    p = copy.deepcopy(clean)
    shutil.copyfile(still, root / "reference-sheet.png")
    p["assets"]["sheet"] = dict(file="reference-sheet.png", asset_role="character", contact_sheet=True)
    rejected("pendant.copied_sheet", gate, "sheet")
    p = copy.deepcopy(clean)
    p["assets"]["sheet"] = dict(file="panels/available.png", asset_role="character", contact_sheet=True)
    p["shots"][0]["inputs"].append(dict(asset="sheet", role="check", purpose="Compare only."))
    approve(p, root, ["generate"])
    prove("pendant.comparison_ok", gate()["action"] == "generate")
    p = copy.deepcopy(clean)
    del p["tools"]["fixture"]["mode_confirmation"]
    approve(p, root, ["generate"])
    rejected("pendant.unconfirmed_mode", gate, "mode")

    p = copy.deepcopy(clean)
    s = p["shots"][0]
    s.pop("locks")
    s.update(method="video-edit", technique_ids=["tracking-shot"],
             transfer=dict(preserve="Keep reins in the left hand.", change="Replace proxies with crimson fabric.",
                           contact="Keep hoof contact.", occlusion="Cape crosses wolves.", exit="Three wolves.",
                           pilot_group="chase"),
             inputs=[dict(asset="motion", role="video_input", purpose="Rehearsed jump."),
                     dict(asset="front", role="check", purpose="Match orientation.")])
    s["direction"].update(camera="Track low then rise after contact.", light="Trace the cape with cool rim light.",
                          beats=[dict(raw_s=[0, 3], action="The horse jumps. Reveal three wolves.")])
    p["assets"]["front"]["for_shot"] = "S01"
    p["assets"]["motion"] = dict(asset_role="motion", file="motion.mp4", for_shot="S01", fps=24, duration_s=3)
    for seconds in (3, 1):
        p["assets"]["motion"]["file"] = f"motion-{seconds}.mp4"
        local_media.ff("-i", str(source), "-t", str(seconds), "-r", "24" if seconds == 3 else "12",
                       str(root / p["assets"]["motion"]["file"]))
        approve(p, root, ["pilot"])
        p["workflow"]["previews"] = {"S01": decision(input_key=workflow.fingerprint(p, s, root, {}))}
        if seconds == 3:
            prove("chase.valid_pilot", gate(op="pilot")["action"] == "pilot")
            prompt = packets()[0]["operator_text"]
            notes["transfer"] = prompt
            prove("chase.appearance_prompt", all(s["transfer"][k] in prompt for k in ("change", "preserve")))
        else:
            rejected("chase.wrong_length", lambda: gate(op="pilot"), "duration")

    p = copy.deepcopy(clean)
    p["delivery"]["duration_s"] = 6
    s = p["shots"][0]
    s.update(pilot_group="letter", method="reference-to-video", locks=[], technique_ids=["reaction-shot"],
             direction=dict(camera="Frame eyes and hand.", light="Keep soft window light on the near eye.",
                            beats=[dict(raw_s=[0, 3], action="Her eyes stop on the letter.")]))
    s["inputs"][0]["role"] = "image_reference"
    p["assets"]["front"]["asset_role"] = "character"
    sibling = copy.deepcopy(s)
    sibling.update(shot_id="S02", edit_range_s=[3, 6])
    p["shots"].append(sibling)
    p["assets"]["test"] = dict(asset_role="pilot", file="motion-3.mp4")
    pilot = decision(asset="test", shot_id="S01")
    p["workflow"]["pilots"] = {"letter": pilot}
    approve(p, root, ["generate"])
    pilot["pilot_key"] = workflow.pilot_key(p, s, root, {})
    if hasattr(workflow, "member_key"):
        pilot["member_keys"] = {"S02": workflow.member_key(p, sibling, root, {})}
    prove("letter.accepted_group", gate("S02")["action"] == "generate")
    local_media.ff("-ss", "2", "-i", str(source), "-frames:v", "1", str(root / "second.png"))
    p["assets"]["second"] = dict(asset_role="character", file="second.png")
    sibling["inputs"][0]["asset"] = "second"
    sibling["direction"]["beats"][0]["action"] = "A different lead pulls off a mask."
    approve(p, root, ["generate"])
    rejected("letter.changed_identity", lambda: gate("S02"), "pilot")
    prove("letter.original_still_valid", gate()["action"] == "generate")
    pilot.update(state="rejected", feedback="Identity lost behind the door.")
    packets()
    production.assemble(path, root / "operator.html")
    page_text = (root / "operator.html").read_text(encoding="utf-8")
    prove("letter.hold_visible", 'data-notice="pilot"' in page_text and "Identity lost" in page_text)
    rejected("letter.rejected", gate, "pilot")
    p = copy.deepcopy(clean)
    p["delivery"]["duration_s"] = 6
    s = p["shots"][0]
    s.update(take="take", source_range_s=[0, 3], take_review=dict(take="take", source_range_s=[0, 3],
             sha256=workflow.file_hash(source), evidence_s=[2, 2.8], observation="Simulated exit checked."))
    p["assets"]["take"] = dict(file=source.name, duration_s=8, fps=24)
    nxt = copy.deepcopy(clean["shots"][0])
    nxt.update(shot_id="S02", edit_range_s=[3, 6], join={"kind": "same-view", "from": "S01", "note": "Same angle."})
    p["shots"].append(nxt)
    independent = copy.deepcopy(clean["shots"][0])
    independent.update(shot_id="S03", edit_range_s=[6, 9])
    p["shots"].append(independent)
    p["delivery"]["duration_s"] = 9
    local_media.ff("-i", str(source), "-vf", "select=eq(n\\,71)", "-frames:v", "1", str(root / "last.png"))
    nxt["inputs"][0]["asset"] = "last"
    p["assets"]["last"] = dict(file="last.png", asset_role="target", from_shot="S01", source_time_s=71/24)
    approve(p, root)
    accept(p, root)
    if hasattr(workflow, "origin_key"):
        p["assets"]["last"]["origin_key"] = workflow.origin_key(p, s, root, {})
    approve(p, root, ["generate"])
    prove("cut.current_source", gate("S02")["action"] == "generate")
    s["take_review"]["verdict"] = "rejected"
    rejected("cut.rejected_parent", lambda: gate("S02"), "S01")
    prove("cut.unrelated_open", gate("S03")["action"] == "generate")
    s["take_review"]["verdict"] = "accepted"
    p["assets"]["take"]["file"] = "mixed-True.mp4"
    rejected("cut.stale_parent", lambda: gate("S02"), "S01")

    replacement = root / "mixed-True.mp4"
    s["take_review"]["sha256"] = workflow.file_hash(replacement)
    accept(p, root)
    local_media.ff("-i", str(replacement), "-vf", "select=eq(n\\,71)", "-frames:v", "1", str(root / "new.png"))
    p["assets"]["last"]["file"] = "new.png"
    if hasattr(workflow, "origin_key"):
        p["assets"]["last"]["origin_key"] = workflow.origin_key(p, s, root, {})
    approve(p, root, ["generate"])
    prove("cut.new_extraction", gate("S02")["action"] == "generate")
    catalog = json.loads((ls / "catalog.json").read_text(encoding="utf-8-sig"))
    routed = library.route(catalog, "بلندر")
    prove("tools.blender", any(z.get("engine") == "blender" for z in routed.get("local_routes", [])))
    prove("tools.graphics", planning.choose(dict(need="graphics", engine="hyperframes"))["route"] == "hyperframes")
    result = planning.choose(dict(need="staging", engine="blender", preview_approved=True, pilot_approved=True,
                                  cost="free", execution="local", model_mode_verified=True, target=True))
    prove("tools.transfer_engine", bool(result["pending"]) and result["engine"] != "blender")
    result = planning.choose(dict(need="transfer", preview_approved=True, pilot_approved=True, pilot_verdict="pending",
                                  engine="fixture", execution="local", model_mode_verified=True, cost="free", target=True))
    prove("tools.pending", any("pilot" in s.lower() for s in result["pending"]))
    flat = root / "still-cut.mp4"
    local_media.ff("-f", "lavfi", "-i", "color=blue:s=320x180:r=24:d=2",
                   "-f", "lavfi", "-i", "color=red:s=320x180:r=24:d=2", "-filter_complex",
                   "[0:v][1:v]concat=n=2:v=1:a=0[v]", "-map", "[v]", "-c:v", "libx264", str(flat))
    proof = local_media.inspect_master(flat, 320, 180, 24, 96, False)
    prove("motion.slide_warning", bool(proof.get("inspect_holds")))


with tempfile.TemporaryDirectory() as tmp:
    run(Path(tmp) / "local cases")
report = dict(local_only=True, checks=outcomes, observations=notes)
if args.output:
    with args.output.open("x", encoding="utf-8") as file:
        json.dump(report, file, ensure_ascii=False, indent=2)
print(json.dumps(report, ensure_ascii=False, indent=2))
if not args.observe and not all(outcomes.values()):
    sys.exit("Review failed cases")
