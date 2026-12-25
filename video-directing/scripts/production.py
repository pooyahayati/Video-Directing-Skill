"""Validate an editable shot handoff and build its offline operator page."""
import argparse
import filecmp
import json
import math
from pathlib import Path
import re
import sys

from bank import has_signal, load_bank, normalized, scene_words, unique_object
from workflow import MAPS, validate_resources
from directing import check_choices
from models import check_binding
from production_page import render
from storyboard import compose, review_fields, write_html
from shot_review import (check_audio, check_hold, check_locked_event, check_timeline,
                         cut_instruction, review_take)


EDITOR_ROLES = {"source", "board", "check", "post"}
SLOTS = MAPS | {"first_frame", "last_frame", "image_reference", "video_reference", "audio_reference", "video_input", "keyframe"}
REFERENCES = {"image_reference", "video_reference", "audio_reference"}
GENERATED = {"text-to-video", "image-to-video", "first-last", "last-frame", "keyframes", "reference-to-video", "video-edit", "extend"}
LOCAL = {"footage", "capture", "edit", "animation"}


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


def read_assets(plan, root, output, required=None):
    assets = mapping(plan.get("assets", {}), "assets")
    for key, asset in assets.items():
        if required is not None and key not in required:
            continue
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
    limits = mapping(tool.get("slot_limits", {}), "slot_limits")
    if set(limits) - slots.keys() or any(type(n) is not int or n < 1 for n in limits.values()):
        raise ValueError("use positive integer limits for known slots")
    return slots


def motion_text(shot, tool):
    direction = mapping(shot.get("direction"), "direction")
    lines = []
    if shot.get("transfer"):
        lines.extend(words(shot["transfer"], k) for k in ("preserve", "change"))
    lines.extend((words(direction, "camera"), words(direction, "light")))
    if shot.get("technique_effect"):
        cue = words(shot["technique_effect"], "cue")
        if not any(cue in line for line in lines):
            lines.append(cue)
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
    field = "performance" if method == "animation" else "direction"
    camera = mapping(shot.get(field), field).get("camera", "") if shot.get(field) else ""
    check_choices(shot, scene_words(camera) if isinstance(camera, str) else "", edit)
    if "story_beat" in shot:
        beat = mapping(shot["story_beat"], "story_beat")
        for key in ("expectation", "change", "witness", "question", "guard"):
            words(beat, key)
        if words(beat, "primary") not in ids:
            raise ValueError("story_beat primary must be a selected technique")
        words(shot, "technique_reason")
        if not number(beat.get("payoff_s")) or not edit[0] <= beat["payoff_s"] < edit[1]:
            raise ValueError("place the story_beat payoff inside the final edit")
        if not number(beat.get("read_s")) or beat["read_s"] <= 0:
            raise ValueError("choose a positive read_s for this specific event")
    if "technique_reason" in shot:
        words(shot, "technique_reason")
    join = mapping(shot.get("join"), "join")
    words(join, "note")
    kind = join.get("kind")
    if kind not in {"cut", "match-action", "same-view", "independent"}:
        raise ValueError("invalid join kind")
    prior = join.get("from")
    if kind in {"match-action", "same-view"} and prior not in previous:
        raise ValueError("the join needs a preceding shot")
    if method == "animation":
        motion = mapping(shot.get("performance"), "performance")
        for field in ("engine", "subject", "trigger", "response", "camera", "light"):
            words(motion, field)
        if words(motion, "trigger").casefold() == words(motion, "response").casefold():
            raise ValueError("name the visible response to the trigger")
        cue = motion.get("cue_s")
        if not number(cue) or not edit[0] <= cue < edit[1]:
            raise ValueError("place the performance cue inside the final shot")
    elif "performance" in shot:
        raise ValueError("performance belongs to an animation shot")
    gen = method in GENERATED
    if gen and not any("video" in techniques[key].targets for key in ids):
        raise ValueError("include a video technique for the motion direction. Keep sound and edit choices alongside it")
    tool = tools.get(shot.get("tool")) if gen else None
    raw = shot.get("generation_duration_s")
    slots = validate_tool(tool, raw) if gen else {}
    if not gen and any(shot.get(f) is not None for f in ("tool", "generation_duration_s", "direction")):
        raise ValueError("local shots take instructions without generator settings")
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
        if set(item) - {"asset", "role", "purpose", "at_s", "approved_reference"}:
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
    if gen:
        check_binding(tool, shot, roles)
        for role, limit in tool.get("slot_limits", {}).items():
            if roles.count(role) > limit:
                raise ValueError(f"{role} exceeds the selected slot limit of {limit}")
    if gen and kind == "same-view":
        required = "video_input" if method == "extend" else "first_frame"
        if not any(item["role"] == required and item.get("from_shot") == prior for item in resolved):
            raise ValueError("same-view continuation needs the selected outgoing cut in the matching input slot")
    if gen and kind == "match-action" and any(item["role"] == "first_frame" and item.get("from_shot") == prior for item in resolved):
        raise ValueError("a new angle needs its own composition; match the phase of action")
    packet = dict(shot)
    for key in ("review_status", "recheck_join", "locked_event", "technique_warnings"):
        packet.pop(key, None)
    if "attention" in packet:
        review_fields(packet)
    packet["resources"] = resolved
    packet["operator_text"] = motion_text(shot, tool) if gen else words(shot, "instruction")
    if gen or method == "animation":
        # Match the actual instruction, not the maker's private rationale or the card title.
        acted = " " + scene_words(packet["operator_text"]) + " "
        effect = packet.get("technique_effect") or {}
        for key in ids:
            terms = techniques[key].card.get("subject_terms")
            if terms and not any(has_signal(acted, term) for term in terms):
                if isinstance(effect, dict) and effect.get("id") == key:
                    continue  # deliberate analogy with a cue and visible witness, validated below
                packet.setdefault("technique_warnings", []).append(
                    f"{key}: show the subject in the action, explain its visible effect or change technique")
    check_audio(packet)
    check_hold(packet, delivery)
    check_wording(packet, [])
    packet["tool_profile"] = tool
    packet["empty_slots"] = [label for role, label in slots.items() if role not in roles]
    return packet


def check_uploads(row, packet, board_dir, project_dir, output):
    """Compare supplied artwork both ways. An external reference needs a recorded decision."""
    panels = row.get("panels")
    if not isinstance(panels, list) or not panels:
        raise ValueError("linked board needs panel pictures")
    declared, guides = [], []
    for panel in panels:
        picture = local_file(board_dir, words(mapping(panel, "panel"), "file"), output)
        if not picture.is_relative_to(project_dir):
            raise ValueError("panel outside project")
        if panel.get("use") != "upload":
            guides.append(picture)
            continue
        slot = words(panel, "slot")
        declared.append((slot, picture))
        options = [project_dir / item["file"] for item in packet["resources"]
                   if item["slot"] == slot and item.get("file")]
        if not any(picture == path.resolve() or filecmp.cmp(picture, path, shallow=False) for path in options):
            raise ValueError(f"board upload {panel['file']} missing from {slot!r}. Check the file and tool slot")

    for item in packet["resources"]:
        if not item["slot"] or not item.get("file"):
            continue
        path = project_dir / item["file"]
        if any(slot == item["slot"] and filecmp.cmp(picture, path, shallow=False)
               for slot, picture in declared):
            continue
        if any(filecmp.cmp(picture, path, shallow=False) for picture in guides):
            raise ValueError(f"board-only picture in {item['slot']}. Confirm and change the panel's use first")
        if not item.get("from_shot"):
            if not isinstance(item.get("approved_reference"), str) or not item["approved_reference"].strip():
                raise ValueError(f"confirm external input {item['asset']} with approved_reference or declare a board upload")


def check_board(path, delivery, packets, project_dir, output, selected=None):
    """Compare explicit facts. The filmmaker still judges meaning and any observed take."""
    board = mapping(json.loads(path.read_text(encoding="utf-8-sig"), object_pairs_hook=unique_object), "board")
    if words(board, "delivery_aspect") != delivery["aspect_ratio"]:
        raise ValueError("board aspect differs from delivery; check the selected board revision")
    rows = board.get("shots")
    if not isinstance(rows, list):
        raise ValueError("board needs a list of shots")
    if selected is not None:
        rows = [r for r in rows if r.get("shot_id") in selected]
    for row, sid in zip(rows, packets):
        other = words(mapping(row, "board shot"), "shot_id")
        if other != sid:
            raise ValueError(f"{sid}: board has {other} here; check shot order and revision")
        packet = packets[sid]
        try:
            times = interval(row.get("edit_range_s"), "board edit")
            if any(not math.isclose(a, b, abs_tol=1e-6) for a, b in zip(times, packet["edit_range_s"])):
                raise ValueError(f"board edit {times} differs from handoff {packet['edit_range_s']}; reconcile the cut")
            review_fields(row)
            check_uploads(row, packet, path.parent, project_dir, output)
            if "locked_event" in row:
                if not row.get("action_cues"):
                    raise ValueError("a locked_event needs action_cues")
                packet["locked_event"] = row["locked_event"]
            if row.get("action_cues"):
                check_wording(packet, row["action_cues"], delivery.get("fps"))
            if "attention" in row:
                packet["attention"] = row["attention"]
        except ValueError as exc:
            raise ValueError(f"{sid}: {exc}") from exc
    if len(rows) != len(packets):
        raise ValueError("board and handoff must cover the same shots; use matching revisions")


GENERIC_WORDS = frozenset((
    "use make the look looks lighting camera a beautiful cinematic framing wonderful shot light nice great "
    "amazing very good perfect tbd todo عالی زیبا سینمایی نور دوربین خیلی خوب"
).split())


def check_wording(packet, groups, fps=None):
    """Flag explicit placeholders and missing locked phrases, never infer orientation from light or framing."""
    def concrete(field, value):
        if not set(normalized(value).split()) - GENERIC_WORDS:
            raise ValueError(f"{field} is a placeholder ({value!r}). Give an observable direction and recheck")

    concrete("acceptance", packet["acceptance"])
    if packet["method"] in GENERATED:
        direction = packet["direction"]
        for field in ("camera", "light"):
            concrete(field, direction[field])
        start, stop = packet["planned_source_range_s"]
        actions = [(b["action"], b["raw_s"]) for b in direction["beats"]
                   if b["raw_s"][0] < stop and b["raw_s"][1] > start]
        where = f"one action overlapping planned raw {start:g}–{stop:g}s"
    else:
        actions = [(packet["instruction"], None)]
        where = "the operator instruction"
    for action, _ in actions:
        concrete("action", action)
    if not groups:
        return
    for action, beat in actions:
        text = f" {normalized(action)} "
        if all(any(f" {normalized(phrase)} " in text for phrase in group) for group in groups):
            if "locked_event" in packet:
                check_locked_event(packet["locked_event"], action, beat, packet.get("planned_source_range_s"),
                                   packet["edit_range_s"], fps)
            return
    expected = " + ".join(" / ".join(group) for group in groups)
    raise ValueError(f"board cues missing together in {where}: {expected}. "
                     "Review the event, restore the intended action or confirm equivalent wording, then rebuild.")


def dependencies(plan, sid):
    """Select the causal closure for a single operation. Preserve the full edit clock."""
    shots = {s["shot_id"]: s for s in plan["shots"]}
    if sid not in shots or len(shots) != len(plan["shots"]):
        raise ValueError("unknown or duplicate shot")
    selected, files, todo = set(), set(), [sid]
    while todo:
        key = todo.pop()
        if key in selected:
            continue
        selected.add(key)
        shot = shots[key]
        assets = {i["asset"] for i in shot["inputs"]}
        if shot.get("take"):
            assets.add(shot["take"])
        group = shot.get("transfer", {}).get("pilot_group") or shot.get("pilot_group")
        pilot = plan.get("workflow", {}).get("pilots", {}).get(group) or {}
        if pilot.get("shot_id"):
            todo.append(pilot["shot_id"])
        if pilot.get("asset"):
            assets.add(pilot["asset"])
        files.update(assets)
        for aid in assets:
            origin = plan["assets"][aid].get("from_shot")
            if origin:
                todo.append(origin)
        join = shot["join"]
        if join.get("kind") in {"same-view", "match-action"} and join.get("from"):
            todo.append(join["from"])
    return selected, files


def verified_plan(plan_path, output=None, *, sid=None):
    """Resolve the same cut, storyboard, resource roles and rules for both deliverables."""
    plan_path = plan_path.resolve()
    if output is not None:
        output = output.resolve()
        if output.suffix.lower() not in {".htm", ".html"} or output == plan_path:
            raise ValueError("choose a separate HTML output file")
    plan = mapping(json.loads(plan_path.read_text(encoding="utf-8-sig"), object_pairs_hook=unique_object), "plan")
    if plan.get("kind") != "shot_handoff" or type(plan.get("version")) is not int or plan["version"] != 1:
        if plan.get("kind") == "directing_plan":
            raise ValueError("This is a directing export. Open the project production.json or follow the migration in references/production-record.md")
        raise ValueError("expected shot_handoff version 1; see references/production-record.md")
    words(plan, "title")
    for field in ("brief", "proof"):
        if field in plan:
            words(plan, field)
    if "workflow" in plan:
        mapping(plan["workflow"], "workflow")
    delivery = mapping(plan.get("delivery"), "delivery")
    if not re.fullmatch(r"[1-9]\d*:[1-9]\d*", words(delivery, "aspect_ratio")):
        raise ValueError("invalid aspect ratio")
    size = re.fullmatch(r"\s*(\d+)\s*[xX×]\s*(\d+)\s*", words(delivery, "size"))
    if size:
        width, height = map(int, size.groups())
        x, y = map(int, delivery["aspect_ratio"].split(":"))
        if min(width, height) <= 0 or not math.isclose(width / height, x / y, rel_tol=0.005):
            raise ValueError("delivery dimensions conflict with the aspect ratio")
    total = delivery.get("duration_s")
    if not number(total) or total <= 0:
        raise ValueError("invalid final duration")
    if "fps" in delivery and (not number(delivery["fps"]) or delivery["fps"] <= 0):
        raise ValueError("invalid delivery frame rate")
    if "labels" in plan:
        mapping(plan["labels"], "labels")
    if plan.get("storyboard_file"):
        local_file(plan_path.parent, plan["storyboard_file"], output)
    selected, required = dependencies(plan, sid) if sid else (None, None)
    assets = read_assets(plan, plan_path.parent, output, required)
    tools = mapping(plan.get("tools", {}), "tools")
    shots = plan.get("shots")
    if not isinstance(shots, list) or not shots:
        raise ValueError("supply at least one shot")
    known = {s.get("shot_id") for s in shots if isinstance(s, dict)}
    for fact, rule in mapping(plan.get("continuity", {}), "continuity").items():
        mapping(rule, fact)
        words(rule, "value")
        if not isinstance(rule.get("required_in", []), list) or set(rule.get("required_in", [])) - known:
            raise ValueError(f"{fact}: unknown required shot in continuity")
    _, techniques = load_bank(Path(__file__).resolve().parents[1] / "references" / "bank")
    packets = {}
    hashes = {}
    last_start = -1
    earlier = set()
    for shot in shots:
        sid = words(mapping(shot, "shot"), "shot_id")
        if selected is not None and sid not in selected:
            earlier.add(sid)
            continue
        if shot["join"].get("from") is not None and shot["join"]["from"] not in earlier:
            raise ValueError(f"{sid}: the join needs a preceding shot")
        earlier.add(sid)
        if sid in packets:
            raise ValueError(f"duplicate shot ID {sid}")
        try:
            packet = shot_packet(shot, tools, assets, packets, delivery, techniques)
            validate_resources(plan, packet, packet["tool_profile"])
            review_take(packet, assets, plan_path.parent, hashes)
            if packet["method"] in LOCAL:
                packet["operator_text"] = cut_instruction(packet["instruction"], packet.get("source_range_s"),
                                                         words(plan, "language") if "language" in plan else "en")
            if packet["edit_range_s"][0] < last_start:
                raise ValueError("shots must be in timeline order")
        except (ValueError, TypeError) as error:
            raise ValueError(f"{sid}: {error}") from error
        packets[sid] = packet
        last_start = packet["edit_range_s"][0]
    ordered = list(packets.values())
    if selected is None:
        check_timeline(ordered, delivery, plan.get("timeline_scope", "full"))
    for i, current in enumerate(ordered):
        if current.get("review_status") == "recheck":
            for j, other in enumerate(ordered):
                dependent = any(item.get("from_shot") == current["shot_id"] for item in other["resources"])
                if dependent or abs(j - i) == 1 or other["join"].get("from") == current["shot_id"]:
                    other["recheck_join"] = True
    board_path = None
    if "storyboard_plan" in plan:
        board_path = local_file(plan_path.parent, plan["storyboard_plan"], output)
        check_board(board_path, delivery, packets, plan_path.parent, output, selected)
        if selected is None and plan.get("storyboard_file"):
            linked = plan_path.parent / plan["storyboard_file"]
            if compose(board_path) != linked.read_text(encoding="utf-8-sig"):
                raise ValueError("storyboard page is stale. Rebuild the linked page from this board before handoff")
    return plan, ordered, board_path


def assemble(plan_path, output, bundle=None):
    plan_path, output = plan_path.resolve(), output.resolve()
    plan, ordered, board_path = verified_plan(plan_path, output)
    page = render(plan, ordered, plan_path.parent, output.parent, plan_path.name)
    if bundle is not None:
        from project_bundle import pack
        pack(bundle, plan_path, plan, ordered, board_path)
    write_html(output, page)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--bundle", type=Path, help="also save a new portable project ZIP")
    args = parser.parse_args()
    assemble(args.plan, args.output, args.bundle)
    print(f"Production page ready: {args.output}")


if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    try:
        main()
    except (OSError, ValueError) as exc:
        print(f"Production error: {exc}", file=sys.stderr)
        sys.exit(2)
