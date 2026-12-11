"""Validate an editable shot handoff and build its offline operator page."""
import argparse
import json
import math
from pathlib import Path
import re
import sys

from bank import load_bank, unique_object
from production_page import render
from storyboard import write_html


EDITOR_ROLES = {"source", "board", "check", "post"}
SLOTS = {"first_frame", "last_frame", "image_reference", "video_reference", "audio_reference", "video_input", "keyframe"}
REFERENCES = {"image_reference", "video_reference", "audio_reference"}
GENERATED = {"text-to-video", "image-to-video", "first-last", "last-frame", "keyframes", "reference-to-video", "video-edit", "extend"}
LOCAL = {"footage", "capture", "edit"}


def mapping(value, name):
    if not isinstance(value, dict):
        raise ValueError(f"{name} must be an object")
    return value


def words(record, key):
    value = record.get(key)
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"missing text for {key}")
    return value.strip()


def number(value):
    return type(value) in (float, int) and math.isfinite(value)


def interval(value, label):
    if (not isinstance(value, list) or len(value) != 2 or not all(number(t) for t in value)
            or not 0 <= value[0] < value[1]):
        raise ValueError(f"invalid {label} interval")
    return value


def local_file(root, relative, output):
    if not isinstance(relative, str) or not relative.strip() or Path(relative).is_absolute():
        raise ValueError(f"expected a relative local file: {relative}")
    path = (root / relative).resolve()
    if not path.is_relative_to(root) or not path.is_file() or path == output:
        raise ValueError(f"missing, conflicting or outside project: {relative}")
    return path


def read_assets(plan, root, output):
    assets = mapping(plan.get("assets", {}), "assets")
    for key, asset in assets.items():
        mapping(asset, key)
        if ("file" in asset) == ("request" in asset):
            raise ValueError(f"{key}: supply either a real file or a request for a missing asset")
        if "file" in asset:
            local_file(root, asset["file"], output)
        else:
            words(asset, "request")
        if "duration_s" in asset and (not number(asset["duration_s"]) or asset["duration_s"] <= 0):
            raise ValueError(f"{key}: invalid asset duration")
        if "fps" in asset and (not number(asset["fps"]) or asset["fps"] <= 0):
            raise ValueError(f"{key}: invalid source frame rate")
    return assets


def validate_tool(tool, raw):
    mapping(tool, "tool")
    for key in ("label", "settings", "source"):
        words(tool, key)
    slots = mapping(tool.get("slots"), "slots")
    if set(slots) - SLOTS or any(not isinstance(v, str) or not v.strip() for v in slots.values()):
        raise ValueError("invalid tool slot mapping")
    if not number(raw) or raw <= 0:
        raise ValueError("choose a positive raw generation duration")
    lengths, limits = tool.get("lengths_s"), tool.get("range_s")
    if (lengths is None) == (limits is None):
        raise ValueError("supply one tool duration policy")
    if lengths is not None:
        if not isinstance(lengths, list) or not all(number(n) and n > 0 for n in lengths) or raw not in lengths:
            raise ValueError("unsupported raw duration for selected mode")
    elif (not isinstance(limits, list) or len(limits) != 2 or not all(number(n) for n in limits)
          or not 0 < limits[0] <= raw <= limits[1]):
        raise ValueError("raw duration outside selected mode limits")
    return slots


def motion_text(shot, tool):
    direction = mapping(shot.get("direction"), "direction")
    lines = [words(direction, "camera"), words(direction, "light")]
    beats = direction.get("beats")
    if not isinstance(beats, list) or not beats:
        raise ValueError("supply timed action beats")
    end = 0
    for beat in beats:
        mapping(beat, "beat")
        start, stop = interval(beat.get("raw_s"), "beat")
        if not math.isclose(start, end, abs_tol=1e-6):
            raise ValueError("raw beats must be consecutive and start at zero")
        action = words(beat, "action")
        lines.append(f"{start:g}–{stop:g}s: {action}" if tool.get("timed_text") else action)
        end = stop
    if not math.isclose(end, shot["generation_duration_s"], abs_tol=1e-6):
        raise ValueError("beats must reach the end of the raw take")
    if direction.get("native_audio"):
        lines.append(words(direction, "native_audio"))
    return " ".join(lines)


def check_method(method, roles, shot, kept):
    uploads = set(roles) - EDITOR_ROLES
    needs = {
        "image-to-video": {"first_frame"}, "first-last": {"first_frame", "last_frame"},
        "last-frame": {"last_frame"}, "keyframes": {"keyframe"},
        "video-edit": {"video_input"}, "extend": {"video_input"}, "footage": {"source"}
    }
    if needs.get(method, set()) - set(roles):
        raise ValueError(f"{method} is missing a required asset role")
    if method == "reference-to-video" and not uploads.intersection(REFERENCES):
        raise ValueError("reference-to-video needs a reference")
    allowed = {
        "text-to-video": set(), "image-to-video": {"first_frame"} | REFERENCES,
        "last-frame": {"last_frame"} | REFERENCES, "first-last": {"first_frame", "last_frame"} | REFERENCES,
        "keyframes": {"keyframe", "first_frame", "last_frame"} | REFERENCES,
        "reference-to-video": REFERENCES, "video-edit": SLOTS, "extend": {"video_input"} | REFERENCES,
    }
    if uploads - allowed.get(method, set()):
        raise ValueError(f"input role conflicts with {method}; choose the method used by the selected mode")
    if roles.count("first_frame") > 1 or roles.count("last_frame") > 1:
        raise ValueError("an opening or ending frame can only be assigned once")
    if "last_frame" in roles:
        if method not in {"first-last", "last-frame", "keyframes", "video-edit"}:
            raise ValueError("choose the correct endpoint method or leave the end slot empty")
        endpoint = mapping(shot.get("endpoint"), "endpoint")
        words(endpoint, "reason")
        at = endpoint.get("at_s")
        if not number(at) or not kept[0] <= at < kept[1]:
            raise ValueError("the required endpoint must be visible inside the kept raw interval")
    elif shot.get("endpoint") is not None:
        raise ValueError("endpoint reason provided without an ending input")


def check_boundary(item, origin, assets, delivery):
    """Validate an extraction in the time base of its source or its edited timeline."""
    timeline = "timeline_time_s" in item
    if timeline and "source_time_s" in item:
        raise ValueError("choose one time base for the reviewed cut frame")
    if timeline:
        span, fps, at = origin["edit_range_s"], delivery.get("fps"), item["timeline_time_s"]
    else:
        take = assets[origin["take"]]
        span, fps, at = origin["source_range_s"], take.get("fps"), item.get("source_time_s")
    if not number(at) or not span[0] <= at < span[1]:
        raise ValueError("record the time of the last included frame inside the reviewed cut")
    if fps and span[1] - at > 1 / fps + 1e-6:
        raise ValueError("the extraction precedes the last included frame")


def shot_packet(shot, tools, assets, previous, delivery, techniques):
    for key in ("shot_id", "title", "sequence_id", "sequence_title", "method_reason", "audio", "acceptance", "next"):
        words(shot, key)
    method = words(shot, "method")
    if method not in GENERATED | LOCAL:
        raise ValueError(f"unknown method {method}")
    edit = interval(shot.get("edit_range_s"), "edit")
    if edit[1] > delivery["duration_s"] + 1e-6:
        raise ValueError("shot falls outside the delivery timeline")
    ids = shot.get("technique_ids")
    if not isinstance(ids, list) or not ids or not all(isinstance(i, str) and i.strip() for i in ids):
        raise ValueError("supply the chosen technique IDs")
    missing = set(ids) - techniques.keys()
    if missing:
        raise ValueError("unknown bank technique: " + ", ".join(sorted(missing)))
    if "technique_reason" in shot:
        words(shot, "technique_reason")
    join = mapping(shot.get("join"), "join")
    words(join, "note")
    kind = join.get("kind")
    if kind not in {"cut", "match-action", "same-view", "independent"}:
        raise ValueError("invalid join kind")
    prior = join.get("from")
    if (prior is not None or kind in {"match-action", "same-view"}) and prior not in previous:
        raise ValueError("the join needs a preceding shot")
    gen = method in GENERATED
    tool = tools.get(shot.get("tool")) if gen else None
    raw = shot.get("generation_duration_s")
    slots = validate_tool(tool, raw) if gen else {}
    if not gen and any(shot.get(f) is not None for f in ("tool", "generation_duration_s", "direction")):
        raise ValueError("real footage, capture and edit take operator instructions")
    planned = shot.get("planned_source_range_s")
    actual = shot.get("source_range_s")
    take = shot.get("take")
    if (take is not None) != (actual is not None):
        raise ValueError("a reviewed source range and its selected take belong together")
    if take is not None and not assets.get(take, {}).get("file"):
        raise ValueError("selected take must be an actual file")
    for span, limit, label in ((planned, raw, "planned raw"), (actual, assets.get(take, {}).get("duration_s"), "observed source")):
        if span is None:
            continue
        start, stop = interval(span, label)
        if limit is not None and stop > limit + 1e-6:
            raise ValueError(f"{label} range exceeds the source")
        if not shot.get("retime_note") and not math.isclose(stop-start, edit[1]-edit[0], abs_tol=1e-5):
            raise ValueError(f"{label} length differs from edit duration; document any retiming")
    if gen and planned is None:
        raise ValueError("generated shot needs a proposed raw in/out")
    items = shot.get("inputs")
    if not isinstance(items, list):
        raise ValueError("inputs must be a list")
    resolved = []
    for item in items:
        mapping(item, "input")
        aid, role, purpose = (words(item, k) for k in ("asset", "role", "purpose"))
        if aid not in assets or role not in EDITOR_ROLES | set(slots):
            raise ValueError(f"unknown asset or unsupported input role: {aid} / {role}")
        asset = assets[aid]
        if set(item) - {"asset", "role", "purpose", "at_s"}:
            raise ValueError("keep asset metadata in the inventory")
        if asset.get("from_shot"):
            origin = previous.get(asset["from_shot"])
            if origin is None or (asset.get("file") and origin.get("source_range_s") is None):
                raise ValueError("derived cut asset requires a preceding shot and a reviewed trim before it is ready")
            if asset.get("file") and role == "first_frame" and kind == "same-view":
                check_boundary(asset, origin, assets, delivery)
        if "at_s" in item and (role != "keyframe" or not number(item["at_s"]) or not 0 <= item["at_s"] <= raw):
            raise ValueError("a timed keyframe must be inside the raw take")
        resolved.append({**asset, **item, "slot": slots.get(role)})
    roles = [item["role"] for item in resolved]
    key_times = [item["at_s"] for item in resolved if item["role"] == "keyframe" and "at_s" in item]
    if any(a >= b for a, b in zip(key_times, key_times[1:])):
        raise ValueError("timed keyframes must appear in ascending order")
    check_method(method, roles, shot, planned)
    if gen and kind == "same-view":
        required = "video_input" if method == "extend" else "first_frame"
        if not any(item["role"] == required and item.get("from_shot") == prior for item in resolved):
            raise ValueError("same-view continuation needs the selected outgoing cut in the matching input slot")
    if gen and kind == "match-action" and any(item["role"] == "first_frame" and item.get("from_shot") == prior for item in resolved):
        raise ValueError("a new angle needs its own composition; match the phase of action")
    packet = dict(shot)
    packet["resources"] = resolved
    packet["operator_text"] = motion_text(shot, tool) if gen else words(shot, "instruction")
    packet["tool_profile"] = tool
    packet["empty_slots"] = [label for role, label in slots.items() if role not in roles]
    return packet


def assemble(plan_path, output):
    plan_path, output = plan_path.resolve(), output.resolve()
    if output.suffix.lower() not in {".htm", ".html"} or output == plan_path:
        raise ValueError("choose a separate HTML output file")
    plan = mapping(json.loads(plan_path.read_text(encoding="utf-8-sig"), object_pairs_hook=unique_object), "plan")
    if plan.get("kind") != "shot_handoff" or type(plan.get("version")) is not int or plan["version"] != 1:
        raise ValueError("expected shot_handoff version 1; see references/production-record.md")
    words(plan, "title")
    for field in ("brief", "proof"):
        if field in plan:
            words(plan, field)
    delivery = mapping(plan.get("delivery"), "delivery")
    if not re.fullmatch(r"[1-9]\d*:[1-9]\d*", words(delivery, "aspect_ratio")):
        raise ValueError("invalid aspect ratio")
    words(delivery, "size")
    total = delivery.get("duration_s")
    if not number(total) or total <= 0:
        raise ValueError("invalid final duration")
    if "fps" in delivery and (not number(delivery["fps"]) or delivery["fps"] <= 0):
        raise ValueError("invalid delivery frame rate")
    if "labels" in plan:
        mapping(plan["labels"], "labels")
    if plan.get("storyboard_file"):
        local_file(plan_path.parent, plan["storyboard_file"], output)
    assets = read_assets(plan, plan_path.parent, output)
    tools = mapping(plan.get("tools", {}), "tools")
    shots = plan.get("shots")
    if not isinstance(shots, list) or not shots:
        raise ValueError("supply at least one shot")
    _, techniques = load_bank(Path(__file__).resolve().parents[1] / "references" / "bank")
    packets = {}
    last_start = -1
    for shot in shots:
        sid = words(mapping(shot, "shot"), "shot_id")
        if sid in packets:
            raise ValueError(f"duplicate shot ID {sid}")
        try:
            packet = shot_packet(shot, tools, assets, packets, delivery, techniques)
            if packet["edit_range_s"][0] < last_start:
                raise ValueError("shots must be in timeline order")
        except (ValueError, TypeError) as error:
            raise ValueError(f"{sid}: {error}") from error
        packets[sid] = packet
        last_start = packet["edit_range_s"][0]
    write_html(output, render(plan, list(packets.values()), plan_path.parent, output.parent))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    assemble(args.plan, args.output)
    print(f"Production page ready: {args.output}")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError) as exc:
        print(f"Production error: {exc}", file=sys.stderr)
        sys.exit(2)
