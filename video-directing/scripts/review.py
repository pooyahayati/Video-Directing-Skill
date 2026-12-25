"""Read-only directing review of a validated project. Never runs a video model."""
import argparse
import hashlib
import json
from pathlib import Path
import sys
from workflow import board_key, notices

from bank import unique_object
from models import profile, mode_issue
from production import mapping, verified_plan, words


def observations(path, revision, shots):
    """Report separate cohorts. Never treat a prediction as audience evidence."""
    if path is None:
        return {}
    doc = mapping(json.loads(path.read_text(encoding="utf-8-sig"), object_pairs_hook=unique_object), "observations")
    if set(doc) != {"revision", "reads"} or doc["revision"] != revision:
        raise ValueError("use observations from this exact plan and board revision")
    if not isinstance(doc["reads"], list) or not doc["reads"]:
        raise ValueError("supply one or more aggregate reads")
    results = {}
    seen = set()
    for read in doc["reads"]:
        fields = {"shot_id", "medium", "cohort", "total", "correct", "uncertain", "next_change"}
        if not isinstance(read, dict) or set(read) != fields:
            raise ValueError("aggregate reads need " + ", ".join(sorted(fields)))
        sid, medium, cohort = (words(read, k) for k in ("shot_id", "medium", "cohort"))
        if sid not in shots or not shots[sid].get("story_beat"):
            raise ValueError(f"{sid}: select a shot with a recorded question")
        if medium not in ("board", "cut") or (sid, medium, cohort) in seen:
            raise ValueError("use one aggregate per shot, medium (board or cut) and cohort")
        seen.add((sid, medium, cohort))
        total, correct, unclear = (read[k] for k in ("total", "correct", "uncertain"))
        if (any(type(n) is not int or n < 0 for n in (total, correct, unclear))
                or not total or correct + unclear > total):
            raise ValueError("invalid audience counts")
        results.setdefault(sid, []).append({
            "cohort": cohort, "medium": medium, "correct": correct, "total": total,
            "uncertain": unclear, "other": total - correct - unclear,
            "correct_fraction": round(correct / total, 4), "next_change": words(read, "next_change"),
        })
    return results


def route(packet):
    tool = packet.get("tool_profile")
    if not tool:
        result = {"method": packet["method"], "operator": packet["operator_text"]}
        if packet["method"] == "animation":
            result["performance"] = packet["performance"]
        return result
    binding = tool.get("binding")
    guide = profile(binding["profile"]) if binding else None
    status = mode_issue(tool) or "operator-confirmed settings"
    return {"method": packet["method"], "tool": tool["label"], "binding": binding,
            "status": status, "guide": guide["file"] if guide else None,
            "settings": tool["settings"], "evidence": tool["source"],
            "generate_s": packet["generation_duration_s"],
            "source_s": packet.get("source_range_s") or packet["planned_source_range_s"],
            "source_basis": "observed" if packet.get("source_range_s") else "planned",
            "assign": [{"asset": item["asset"], "slot": item["slot"], "role": item["role"],
                        "input": item.get("file"), "needed": item.get("request"), "at_s": item.get("at_s")}
                       for item in packet["resources"] if item.get("slot")],
            "leave_empty": packet["empty_slots"], "audio_mode": packet.get("audio_mode"),
            "prompt": packet["operator_text"]}


def review(path, reads=None):
    path = path.resolve()
    plan, packets, board = verified_plan(path)
    # Bind evidence to the editable plan and linked board. A replaced external take
    # or separate cut also needs a fresh revision label from the filmmaker.
    cache = {}
    versions = [plan, [board_key(plan, p, path.parent, cache) for p in packets]]
    if board:
        versions.append(json.loads(board.read_text(encoding="utf-8-sig"), object_pairs_hook=unique_object))
    revision = hashlib.sha256(json.dumps(versions, sort_keys=True, allow_nan=False).encode()).hexdigest()
    groups = observations(reads, revision, {p["shot_id"]: p for p in packets})
    result = []
    previous = None
    for p in packets:
        sid = p["shot_id"]
        start, end = p["edit_range_s"]
        beat = p.get("story_beat")
        path_in = p.get("attention")
        questions = []
        if not p.get("technique_reason"):
            questions.append("Which visible or audible change justifies this choice?")
        if not path_in:
            questions.append("Where should attention land, and what could compete?")
        if p.get("review_status") == "recheck" or p.get("recheck_join"):
            questions.append("Review the changed action and its adjacent joins again.")
        link = None
        if previous is not None:
            prior = previous.get("attention") or {}
            link = {"from": previous["shot_id"], "out": prior.get("next"),
                    "in": (path_in or {}).get("first"), "join": p["join"]["note"]}
            if set(previous["technique_ids"]) == set(p["technique_ids"]):
                questions.append("Would removing this repeated setup lose new evidence or a deliberate echo?")
            if beat and previous.get("story_beat", {}).get("change") == beat["change"]:
                questions.append("The change repeats. Identify the new consequence or try a shorter cut.")
        hold = round(end - beat["payoff_s"], 6) if beat else None
        if beat and hold < beat["read_s"]:
            questions.append("The planned reading time is short. Reveal earlier or trim later within available material.")
        result.append({"shot_id": sid, "sequence": p["sequence_id"], "edit_s": [start, end],
                       "techniques": p["technique_ids"], "why": p.get("technique_reason"),
                       "attention": path_in, "join": link, "story_beat": beat,
                       "planned_reading_room_s": hold, "check": p["acceptance"],
                       "route": route(p), "review_questions": questions, "human_reads": groups.get(sid)})
        result[-1]["notices"] = notices(plan, packets, p, path.parent)
        previous = p
    return {"title": plan["title"], "revision": revision, "shots": result}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", type=Path)
    parser.add_argument("--reads", type=Path, help="local anonymous counts for this revision only")
    args = parser.parse_args()
    print(json.dumps(review(args.plan, args.reads), ensure_ascii=False, indent=2, allow_nan=False))


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    try:
        main()
    except (OSError, ValueError) as error:
        sys.exit(f"Review: {error}")
