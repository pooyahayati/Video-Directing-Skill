"""Export a direct cut of measured, reviewed takes for a local finishing tool."""
import argparse
import json
import math
from pathlib import Path
import re
import sys

from production import verified_plan, words
import workflow


def review_files(plan, root):
    """Snapshot linked evidence that can change after the cut has left the director."""
    paths = set()
    for shot in plan["shots"]:
        for item in shot["inputs"]:
            asset = plan["assets"][item["asset"]]
            if asset.get("file"):
                paths.add(root / asset["file"])
    for pilot in plan.get("workflow", {}).get("pilots", {}).values():
        asset = plan.get("assets", {}).get(pilot.get("asset"), {})
        if asset.get("file"):
            paths.add(root / asset["file"])
    if plan.get("storyboard_plan"):
        board = (root / plan["storyboard_plan"]).resolve()
        paths.add(board)
        data = json.loads(board.read_text(encoding="utf-8-sig"))
        for shot in data["shots"]:
            paths.update(board.parent / p["file"] for p in shot["panels"])
    elif plan.get("storyboard_file"):
        paths.add(root / plan["storyboard_file"])
    return {f.relative_to(root.resolve()).as_posix(): workflow.file_hash(f)
            for f in sorted({p.resolve() for p in paths})}


def cut_list(path, sound):
    path = path.resolve()
    before = workflow.file_hash(path)
    plan, shots, _ = verified_plan(path)
    delivery = plan["delivery"]
    size = re.fullmatch(r"\s*(\d+)\s*[xX×]\s*(\d+)\s*", words(delivery, "size"))
    if not size or not delivery.get("fps") or plan.get("timeline_scope", "full") != "full":
        raise ValueError("the local cut needs exact pixels, fps and a full timeline")
    if sound not in {"original", "mix", "silent"}:
        raise ValueError("choose original take audio, a finished mix or silence")
    if sound != "silent" and all(shot.get("audio_mode") == "silent" or "audio" in shot.get("locks", []) for shot in shots):
        raise ValueError("the approved plan is silent. Revise its sound decision first")
    if sound == "original" and any(shot.get("audio_mode") == "post" or "audio" in shot.get("locks", [])
                                   or shot.get("audio_mode") == "silent" for shot in shots):
        raise ValueError("source audio would override a shot decision. Prepare the approved mix")
    fps = delivery["fps"]
    cursor = 0
    cuts = []
    for shot in shots:
        sid = shot["shot_id"]
        start, end = shot["edit_range_s"]
        if not math.isclose(start, cursor / fps, abs_tol=1e-6) or shot.get("retime_note"):
            raise ValueError(f"{sid}: finish gaps, overlaps and retiming in the selected editor")
        if shot.get("review_status") != "observed" or shot.get("recheck_join"):
            raise ValueError(f"{sid}: inspect the take, exact trim and joins before exporting")
        stop = round(end * fps)
        if stop <= cursor or not math.isclose(end, stop / fps, abs_tol=1e-6):
            raise ValueError(f"{sid}: place the cut on an output frame boundary")
        review = shot["take_review"]
        if shot["method"] == "animation":
            cue = shot["performance"]["cue_s"] - start + shot["source_range_s"][0]
            a, b = review["evidence_s"]
            if not a <= cue < b:
                raise ValueError(f"{sid}: inspect the performance cue inside the selected take")
        source = plan["assets"][shot["take"]]
        quiet = shot.get("audio_mode") == "silent" or "audio" in shot.get("locks", [])
        cuts.append({"shot_id": sid, "silence": quiet, "take": shot["take"], "review_key": review.get("review_key"), "file": source["file"], "sha256": review["sha256"],
                     "source_range_s": shot["source_range_s"], "frames": [cursor, stop],
                     "inspect_s": [start + t - shot["source_range_s"][0] for t in review["evidence_s"]],
                     "check": shot["acceptance"], "observation": review["observation"]})
        cursor = stop
    workflow.check(plan, shots, path.parent, "assemble")
    if plan["workflow"]["allow"]["assemble"].get("sound") != sound:
        raise ValueError("use the approved assembly sound mode")
    if sound == "mix" and not re.fullmatch(r"[a-f0-9]{64}", plan["workflow"]["allow"]["assemble"].get("mix_sha256", "")):
        raise ValueError("record the approved audio mix digest")
    if workflow.file_hash(path) != before:
        raise ValueError("the plan changed during review")
    doc = {"kind": "directed_cut", "version": 2, "plan": path.name, "plan_sha256": before,
           "width": int(size[1]), "height": int(size[2]), "fps": fps, "frames": cursor,
           "sound": sound, "shots": cuts, "review_files": review_files(plan, path.parent)}
    doc["cut_sha256"] = workflow.digest(doc)
    return doc


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--sound", choices=("original", "mix", "silent"), required=True)
    args = parser.parse_args()
    if args.output.resolve().parent != args.plan.resolve().parent or args.output.suffix.lower() != ".json":
        raise ValueError("choose a new JSON file beside production.json to preserve relative media paths")
    data = cut_list(args.plan, args.sound)
    with args.output.open("x", encoding="utf-8") as out:
        json.dump(data, out, ensure_ascii=False, indent=2)
        out.write("\n")
    print(f"Cut list only. {len(data['shots'])} reviewed shots, {data['frames']} frames.")


if __name__ == "__main__":
    try:
        main()
    except (ValueError, KeyError, TypeError, OSError) as exc:
        sys.exit(f"Cut list: {exc}")
