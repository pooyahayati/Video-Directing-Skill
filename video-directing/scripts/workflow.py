"""Read-only production checks. No prompt, observation or file grants consent."""
import argparse
import hashlib
import json
import math
from pathlib import Path
import sys
from models import mode_issue
from input_media import check_inputs
from directing import direction_issues

from bank import unique_object

ROLES = {"proxy", "motion", "character", "environment", "style", "target", "control",
         "source", "board", "pilot", "final_take"}
MAPS = {"depth", "mask", "pose", "edge", "normal", "vectors"}
STAGES = ("concept", "brief", "script", "style", "cast", "environment", "board")
LIMITS = {"plan": (), "design": ("design",), "board": ("design", "board"),
          "preview": ("design", "board", "preview"), "pilot": ("design", "board", "preview", "pilot"),
          "film": ("design", "board", "preview", "pilot", "generate", "assemble")}
HOLD = {"pending", "revise", "rejected"}


def need(condition, message):
    if not condition:
        raise ValueError(message)


def text(value):
    return isinstance(value, str) and bool(value.strip())


def digest(data):
    return hashlib.sha256(json.dumps(data, sort_keys=True, ensure_ascii=False, allow_nan=False,
                                     separators=(",", ":")).encode()).hexdigest()


def file_hash(path):
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def decision(item, label, sid=None, optional=False):
    states = {"approved", "delegated"}
    if optional:
        states.add("not-applicable")
    need(isinstance(item, dict) and item.get("state") in states and text(item.get("evidence")),
         f"{label}: record the scoped decision and evidence before continuing")
    if "shots" in item:
        need(isinstance(item["shots"], list) and sid and sid in item["shots"],
             f"{label}: decision does not cover {sid or 'the whole operation'}")


def authorize(plan, action, sid=None):
    w = plan.get("workflow", {})
    need(isinstance(w, dict) and action in LIMITS.get(w.get("scope"), ()),
         f"{action}: outside the confirmed scope. Check workflow.scope")
    need(plan.get("approval", "approved") not in HOLD and plan.get("scope", w["scope"]) == w["scope"],
         "resolve conflicting project scope or approval")
    path = w.get("path", "film")
    if path == "existing-edit":
        need(action == "assemble" and all(s["method"] in {"footage", "capture", "edit"}
             and s.get("take") for s in plan["shots"]), "existing-edit only covers measured recordings")
        required = ("edit",)
    elif path == "rehearsal":
        need(action == "preview" and w["scope"] == "preview", "rehearsal ends at the preview")
        required = ("framing",)
    else:
        need(path == "film", "unknown workflow path")
        required = STAGES[:2] if action == "design" else STAGES[:-1] if action == "board" else STAGES
    for stage in required:
        decision(w.get("decisions", {}).get(stage), stage, sid, stage in {"cast", "environment"})
    decision(w.get("allow", {}).get(action), action, sid)
    return w


def check_continuity(plan, shot, resources):
    """Only enforce declared visible facts on the final edit clock. Never infer pixels."""
    start, stop = shot["edit_range_s"]
    rules = plan.get("continuity", {})
    for item in [shot, *resources]:
        need(isinstance(item.get("visible", {}), dict), "declare visible facts as a map")
        for fact, value in item.get("visible", {}).items():
            rule = rules.get(fact)
            need(isinstance(rule, dict) and text(value) and value == rule.get("value"),
                 f"{fact}: missing or conflicting protected fact")
            span = rule.get("range_s", [0, plan["delivery"]["duration_s"]])
            need(isinstance(span, list) and len(span) == 2 and
                 all(type(t) in (float, int) and math.isfinite(t) for t in span)
                 and 0 <= span[0] <= start < stop <= span[1] <= plan["delivery"]["duration_s"],
                 f"{fact}: visible outside its story window. Split the shot or remove the reference")
    for fact, rule in rules.items():
        if shot["shot_id"] in rule.get("required_in", []):
            need(fact in shot.get("visible", {}), f"{fact}: declare the required on-screen state")


def validate_resources(plan, shot, tool):
    """Catch incompatible assignments even on a draft. Board/check sources never upload."""
    locks = shot.get("locks", [])
    if "free_only" in locks and tool:
        need(tool.get("cost") == "free", "free_only: choose a verified free operation")
    if "exact_marks" in locks:
        need(text(shot.get("mark_protection")), "exact_marks: specify the protected original and inspection")
    exposed = []
    for item in shot["resources"]:
        role, kind = item["role"], item.get("asset_role")
        if kind is not None:
            need(kind in ROLES, f"unknown asset role {kind}")
        if role in {"board", "check", "post"}:
            continue
        exposed.append(item)
        if role in {"first_frame", "last_frame", "keyframe", "image_reference"}:
            need(not item.get("contact_sheet"), "contact sheet in a single-view slot. Use one matching reference")
        if kind in {"character", "environment", "style"}:
            need(role == "image_reference" and not item.get("contact_sheet"),
                 "use one matching reference view or a shot-specific target frame")
        if kind == "target":
            need(role in {"image_reference", "keyframe", "first_frame", "last_frame"}, "target needs an image slot")
        if kind == "motion":
            need(role in {"video_input", "video_reference"} and shot.get("transfer"),
                 "motion preview requires a linked transfer")
        need(kind not in {"proxy", "board", "pilot"}, "temporary asset cannot be a production input")
        if role in MAPS or kind == "control":
            need(role in MAPS and kind == "control" and item.get("channel") == role
                 and tool and role in tool["slots"], "unsupported or mismatched control channel")
            need(text(item.get("alignment")), "record matching crop, frame clock and control format")
    selected = plan["assets"].get(shot.get("take"))
    check_continuity(plan, shot, exposed + ([selected] if selected else []))
    tr = shot.get("transfer")
    if tr is None:
        if "pilot_group" in shot:
            need(text(shot["pilot_group"]), "name the pilot group")
        return
    need(isinstance(tr, dict) and shot["method"] == "video-edit", "transfer needs a video-edit shot")
    for key in ("preserve", "change", "contact", "occlusion", "exit", "pilot_group"):
        need(text(tr.get(key)), f"transfer needs {key}")
    motion = [r for r in exposed if r["role"] == "video_input"]
    need(len(motion) == 1 and motion[0].get("asset_role") == "motion", "select exactly one preview video")
    targets = [r for r in shot["resources"] if r.get("asset_role") == "target" and r["role"] != "board"]
    need(len(targets) == 1 and targets[0]["role"] in {"check", "image_reference", "keyframe", "first_frame"},
         "link one matching target, use check for a visual guide without an upload slot")
    need(not targets[0].get("contact_sheet"), "supply a single target, not a contact sheet")
    check_continuity(plan, shot, targets)
    need(motion[0].get("for_shot") == targets[0].get("for_shot") == shot["shot_id"],
         "motion and target must belong to this shot")
    if motion[0].get("file"):
        need(motion[0].get("duration_s") == shot["generation_duration_s"],
             "preview duration must match the raw video input including handles")


def asset_identity(plan, key, root, cache):
    asset = plan["assets"][key]
    path = (root / asset["file"]).resolve() if asset.get("file") else None
    if path:
        need(path.is_relative_to(root.resolve()), "asset outside project")
        if path not in cache:
            cache[path] = file_hash(path)
    return asset, cache.get(path)


def board_key(plan, shot, root, cache):
    """Hash the visible decision for this position, independent of presentation HTML."""
    sid = shot["shot_id"]
    order = [s["shot_id"] for s in plan["shots"]]
    i = order.index(sid)
    payload = [plan.get("workflow", {}).get("board_revision"), plan["delivery"],
               order[max(i-1, 0):i+2], shot.get("edit_range_s"), shot.get("join")]
    if plan.get("storyboard_plan"):
        board = (root / plan["storyboard_plan"]).resolve()
        need(board.is_relative_to(root.resolve()), "storyboard outside project")
        lookup = ("board", board)
        if lookup not in cache:
            doc = json.loads(board.read_text(encoding="utf-8-sig"), object_pairs_hook=unique_object)
            cache[lookup] = {r["shot_id"]: r for r in doc["shots"]}
        row = cache[lookup][sid]
        payload.append(row)
        for panel in row["panels"]:
            file = (board.parent / panel["file"]).resolve()
            need(file.is_relative_to(root.resolve()), "panel outside project")
            if file not in cache:
                cache[file] = file_hash(file)
            payload.append(cache[file])
    elif plan.get("storyboard_file"):
        file = (root / plan["storyboard_file"]).resolve()
        need(file.is_relative_to(root.resolve()), "storyboard outside project")
        if file not in cache:
            cache[file] = file_hash(file)
        payload.append(cache[file])
    else:
        payload.append(shot.get("composition"))
    return digest(payload)


def origin_key(plan, shot, root, cache):
    """A frame extraction depends on the particular take, trim and verdict."""
    review = shot.get("take_review") or {}
    return digest([shot["shot_id"], shot.get("take"), shot.get("source_range_s"),
                   review.get("verdict"), review.get("sha256"),
                   asset_identity(plan, shot["take"], root, cache) if shot.get("take") else None])


def member_key(plan, shot, root, cache):
    """A sibling can retain its trial across changes to non-creative operator notes."""
    fields = ("method", "tool", "direction", "transfer", "performance", "pilot_group",
              "visible", "locks", "generation_duration_s", "acceptance", "inputs",
              "technique_effect", "technique_ids", "audio_mode", "audio")
    return digest([shot["shot_id"], {k: shot.get(k) for k in fields},
                   plan.get("tools", {}).get(shot.get("tool")), board_key(plan, shot, root, cache),
                   [asset_identity(plan, i["asset"], root, cache) for i in shot["inputs"]
                    if i["role"] not in {"post", "board"}]])


def require_origin(plan, packets, shot, root, cache):
    # A→B→C must also recheck A when only C is requested.
    marker = ("lineage", shot["shot_id"])
    if marker in cache:
        return
    for item in shot["resources"]:
        sid = item.get("from_shot")
        if not sid or item["role"] in {"board", "check", "post"}:
            continue
        parent = next((p for p in packets if p["shot_id"] == sid), None)
        need(parent and parent.get("take_review") and parent.get("take"),
             f"{sid}: review the source take before using its derived media")
        require_origin(plan, packets, parent, root, cache)
        final_check(plan, parent, root, cache)
        need(item.get("origin_key") == origin_key(plan, parent, root, cache),
             f"{sid}: re-extract from the current accepted trim and record origin_key")
    cache[marker] = True


def check_sheet_aliases(plan, shot, root, cache):
    """An identical copy of a known sheet is still a sheet. Comparison alone is allowed."""
    singles = {"first_frame", "last_frame", "image_reference", "keyframe"}
    uploads = [item["asset"] for item in shot["resources"]
               if item["role"] in singles or item.get("asset_role") == "target" and shot.get("transfer")]
    if not uploads:
        return
    for key, asset in plan["assets"].items():
        if not asset.get("contact_sheet") or not asset.get("file"):
            continue
        file = (root / asset["file"]).resolve()
        if not file.is_relative_to(root.resolve()) or not file.is_file():
            continue
        sheet = asset_identity(plan, key, root, cache)[1]
        need(not any(asset_identity(plan, aid, root, cache)[1] == sheet for aid in uploads),
             f"{shot['shot_id']}: contact sheet copied to a single-view slot. Select one view")


def sound_check(plan, shots):
    grant = plan["workflow"]["allow"]["assemble"]
    mode = grant.get("sound")
    need(mode in {"original", "mix", "silent"}, "approve the assembly sound")
    quiet = [s.get("audio_mode") == "silent" or "audio" in s.get("locks", []) for s in shots]
    need(mode == "silent" or not all(quiet), "the approved plan is silent")
    if mode == "original":
        need(not any(quiet) and all(s.get("audio_mode") != "post" for s in shots),
             "source audio would override a shot decision")
    if mode == "mix":
        import re
        need(re.fullmatch(r"[a-f0-9]{64}", grant.get("mix_sha256", "")), "record the approved audio mix digest")


def fingerprint(plan, shot, root, cache, final=False):
    """Bind the chosen inputs and direction, excluding later permissions and UI notes."""
    sid = shot["shot_id"]
    position = next(i for i, s in enumerate(plan["shots"]) if s["shot_id"] == sid)
    shot = plan["shots"][position]
    ignored = {"take", "take_review", "source_range_s", "next", "operator_text",
               "resources", "review_status", "recheck_join", "tool_profile", "empty_slots", "locked_event"}
    row = {k: val for k, val in shot.items() if k not in ignored}
    refs = {i["asset"]: asset_identity(plan, i["asset"], root, cache) for i in shot["inputs"]}
    facts = {k: v for k, v in plan.get("continuity", {}).items() if
             k in shot.get("visible", {}) or any(k in a.get("visible", {}) for a, _ in refs.values())
             or shot["shot_id"] in v.get("required_in", [])}
    payload = [plan["delivery"], row, refs, facts, plan.get("tools", {}).get(shot.get("tool")),
               board_key(plan, shot, root, cache)]
    for asset, _ in refs.values():
        if asset.get("from_shot"):
            parent = next(s for s in plan["shots"] if s["shot_id"] == asset["from_shot"])
            payload.append(origin_key(plan, parent, root, cache))
    if final:
        review = shot["take_review"]
        # The adjacent selected trims determine what can actually be seen at the join.
        for index in (position-1, position+1):
            if 0 <= index < len(plan["shots"]):
                neighbor = plan["shots"][index]
                payload.append([neighbor["shot_id"], neighbor.get("edit_range_s"), neighbor.get("take"),
                                neighbor.get("source_range_s"), neighbor.get("take_review", {}).get("sha256")])
        payload.extend([shot["take"], asset_identity(plan, shot["take"], root, cache), shot["source_range_s"],
                        {k: val for k, val in review.items() if k != "review_key"}])
    return digest(payload)


def pilot_group(shot):
    return shot.get("transfer", {}).get("pilot_group") or shot.get("pilot_group")


def pilot_key(plan, shot, root, cache):
    group = pilot_group(shot)
    pilot = plan["workflow"].get("pilots", {}).get(group, {})
    aid = pilot.get("asset")
    asset = plan.get("assets", {}).get(aid, {})
    need(asset.get("asset_role") == "pilot" and asset.get("file"), f"{group}: supply a reviewed pilot file")
    _, content = asset_identity(plan, aid, root, cache)
    members = [s for s in plan["shots"] if pilot_group(s) == group]
    hero = next((s for s in members if s["shot_id"] == pilot.get("shot_id")), None)
    need(hero, f"{group}: identify the pilot shot")
    need(shot.get("tool") == hero.get("tool"), "a different tool needs its own pilot")
    return digest([aid, content, fingerprint(plan, hero, root, cache)])


def final_check(plan, shot, root, cache):
    sid = shot["shot_id"]
    asset = plan["assets"][shot["take"]]
    need(asset.get("asset_role") == "final_take" and all(
        r.get("allowed_for_final", True) is True and r.get("stage", "final") == "final"
        and r.get("asset_stage", "final") == "final" for r in (shot, asset)),
        f"{sid}: select a final_take. Temporary or preview material cannot enter the cut")
    for other in plan["assets"].values():
        if other.get("asset_role") in {"motion", "proxy", "pilot", "control", "board"} and other.get("file"):
            path = (root / other["file"]).resolve()
            if not path.is_relative_to(root.resolve()) or not path.is_file():
                continue  # unrelated pending asset outside a focused inspection
            if path not in cache:
                cache[path] = file_hash(path)
            need(cache[path] != shot["take_review"]["sha256"], f"{sid}: temporary media reused as a final take")
    review = shot["take_review"]
    need(shot.get("review_status") == "observed" and not shot.get("recheck_join"),
         f"{sid}: inspect the take, exact trim and joins before exporting")
    need(review.get("verdict") == "accepted", f"{sid}: record accepted, revise or rejected after watching")
    need(review.get("review_key") == fingerprint(plan, shot, root, cache, True),
         f"{sid}: review changed. Inspect the shot, inputs, criteria and joins again")


def check(plan, shots, root, action, sid=None):
    w = authorize(plan, action, sid)
    if action in ("design", "board"):
        import re
        size = plan.get("delivery", {}).get("size", "")
        need(text(size) and re.fullmatch(r"\s*[1-9]\d*\s*[×xX]\s*[1-9]\d*\s*", size),
             "choose delivery dimensions before images")
        ratio = plan["delivery"].get("aspect_ratio")
        if ratio:
            x, y = map(int, ratio.split(":"))
            a, b = map(int, re.split("[×xX]", size))
            need(x > 0 and y > 0 and math.isclose(x/y, a/b, rel_tol=0.005), "board aspect conflicts with dimensions")
        return {"action": action}
    if action == "assemble":
        need(not sid and plan.get("timeline_scope", "full") == "full", "assembly covers the full timeline")
        sound_check(plan, shots)
    else:
        need(sid, "name the shot in scope")
    selected = [s for s in shots if not sid or s["shot_id"] == sid]
    need(selected, "unknown shot")
    cache = {}
    for shot in selected:
        key = shot["shot_id"]
        tr = shot.get("transfer")
        if w.get("path", "film") == "film":
            board = w["decisions"]["board"]
            need(board.get("board_keys", {}).get(key) == board_key(plan, shot, root, cache),
                 f"{key}: review this board version before execution")
        if action in {"generate", "pilot", "assemble"}:
            require_origin(plan, shots, shot, root, cache)
        if action == "preview":
            need(tr or shot["method"] == "animation", "use a preview only for a staged shot")
            continue
        if action in {"generate", "pilot"}:
            for r in shot["resources"]:
                if r["role"] not in {"check", "board", "post"}:
                    need(r.get("file") and r.get("asset_role") in ROLES,
                         f"{key}: resolve and classify {r['asset']} before execution")
            problems = list(direction_issues(shot))
            need(not problems, f"{key}: " + " / ".join(problems))
            tool = shot["tool_profile"]
            if tool:
                problem = mode_issue(tool)
                need(not problem, f"{key}: {problem}")
                check_sheet_aliases(plan, shot, root, cache)
                check_inputs(plan, shot, root, cache)

                def external_permission(name):
                    grant = w["allow"].get(name)
                    decision(grant, name, key)
                    need(grant.get("input_keys", {}).get(key) == fingerprint(plan, shot, root, cache),
                         f"{key}: {name} requires the current inputs, prompt and provider")
                need(tool.get("execution") in {"local", "hosted"}, "state whether the tool runs locally or hosted")
                need(tool.get("cost") in {"free", "paid"}, "confirm cost before submitting")
                if tool["execution"] == "hosted":
                    need(w.get("offline") is False, "confirm online use before submission")
                    external_permission("upload")
                if tool["cost"] == "paid":
                    external_permission("spend")
        if action in {"generate", "pilot"}:
            need(w["allow"][action].get("input_keys", {}).get(key) == fingerprint(plan, shot, root, cache),
                 f"{key}: {action} requires current inputs and direction")
        if action == "pilot":
            need(text(pilot_group(shot)), "name the pilot group before a trial")
        if tr:
            if shot.get("blockout", {}).get("motion_checks"):
                from motion_study import measure
                frames = round(shot["generation_duration_s"] * plan["delivery"]["fps"])
                issues = measure(shot["blockout"], frames)["issues"]
                need(not issues, f"{key}: review motion. " + " / ".join(issues))
            preview = w.get("previews", {}).get(key)
            decision(preview, f"{key} preview", key)
            need(all(r.get("file") for r in shot["resources"] if r.get("asset_role") in {"motion", "target"}),
                 f"{key}: supply the preview and matching target")
            need(preview.get("input_key") == fingerprint(plan, shot, root, cache),
                 f"{key}: preview inputs changed. Review timing and the target frame")
        group = pilot_group(shot)
        if group and action not in {"pilot", "preview"}:
            pilot = w.get("pilots", {}).get(group)
            decision(pilot, f"{group} pilot", key)
            if key != pilot.get("shot_id"):
                need(pilot.get("member_keys", {}).get(key) == member_key(plan, shot, root, cache),
                     f"{group}: pilot does not cover this identity, action or setup. Review a new trial")
            need(pilot.get("pilot_key") == pilot_key(plan, shot, root, cache),
                 f"{group}: recheck the pilot against the current transfer")
        if action == "assemble":
            need(shot.get("take_review") and shot.get("take"), f"{key}: inspect the take before assembly")
            final_check(plan, shot, root, cache)
    return {"action": action, "shots": [s["shot_id"] for s in selected]}


def notices(plan, shots, shot, root):
    """Separate operator advice, evidence and authorization. Never return private consent text."""
    w = plan.get("workflow", {})
    sid = shot["shot_id"]
    results = []

    def add(kind, message, fa):
        results.append({"kind": kind, "message": message, "fa": fa})

    pilot = w.get("pilots", {}).get(pilot_group(shot)) or {}
    if pilot.get("state") in {"rejected", "revise"}:
        feedback = str(pilot.get("feedback", ""))
        add("pilot", "Stop the batch. Correct the failed interval and show a new pilot. " + feedback,
            "تولید گروه متوقف است. بازهٔ مشکل‌دار را اصلاح کن و نمونهٔ تازه را برای تأیید نشان بده. " + feedback)
    if shot.get("recheck_join"):
        add("join", "Recheck the source take and the cut before continuing.",
            "برداشت قبلی و محل برش را دوباره بررسی کن.")
    for issue in direction_issues(shot):
        if issue.startswith("reading"):
            add("reading", issue, "فرصت دیدن نتیجه کوتاه است. نتیجه را زودتر نشان بده یا دیرتر برش بزن.")
        else:
            add("direction", issue, "دستور نما را با قفل‌های صحنه و انتخاب تکنیک هماهنگ کن.")
    tool = shot.get("tool_profile")
    if tool and (issue := mode_issue(tool)):
        add("mode", issue, "مدل، حالت، محیط و تاریخ بررسی تنظیمات را تأیید کن.")
    if shot.get("take") and not results and (w or not tool):
        review = shot.get("take_review") or {}
        verdict = review.get("verdict")
        if verdict in {"rejected", "revise"}:
            add("take", "Revise or replace this take. Review it before editing.",
                "برداشت را اصلاح یا جایگزین کن و پیش از تدوین دوباره نشان بده.")
        elif shot.get("review_status") != "observed" or verdict != "accepted":
            add("take", "Review the existing take and its cut. Decide whether to keep it before exporting.",
                "برداشت موجود و محل برش را ببین و دربارهٔ نگه داشتن آن تصمیم بگیر. خروجی هنوز مجاز نیست.")
        elif review.get("review_key") != fingerprint(plan, shot, root, {}, True):
            add("take", "The reviewed material changed. Show the current take and cut again.",
                "محتوای بازبینی‌شده تغییر کرده است. برداشت و برش فعلی را دوباره نشان بده.")
        else:
            try:
                authorize(plan, "assemble")
            except (TypeError, KeyError, ValueError):
                add("edit", "Keep this take. Confirm edit scope and sound before exporting.",
                    "برداشت را نگه دار. پیش از خروجی، محدودهٔ تدوین و وضعیت صدا را تأیید کن.")

    if w and not results and (tool or shot["method"] == "animation") and not shot.get("take"):
        action = "generate"
        if pilot_group(shot) and pilot.get("state") not in {"approved", "delegated"}:
            action = "pilot"
        if w.get("scope") == "preview" or (shot.get("transfer") and sid not in w.get("previews", {})):
            action = "preview"
        try:
            check(plan, shots, root, action, sid)
        except (ValueError, KeyError, TypeError, OSError) as exc:
            add("hold", f"Before {action}: {exc}", "اجرای این نما معلق است. مورد مشخص‌شده را بررسی کن.")
        else:
            if action != "generate":
                add(action, "Show only the motion rehearsal." if action == "preview" else "Review one trial before the batch.",
                    "فقط تمرین حرکت را نشان بده." if action == "preview" else "ابتدا یک نمونه را برای تأیید نشان بده.")
    return results


def report(plan, shots, root):
    """Offer keys for inspected material. Never fill decisions or verdicts."""
    cache, rows = {}, []
    for shot in shots:
        sid = shot["shot_id"]
        row = {"shot": sid, "method": shot["method"], "reason": shot["method_reason"],
               "next": shot["next"], "observed": shot.get("review_status") == "observed",
               "verdict": shot.get("take_review", {}).get("verdict", "pending")}
        row["board_key"] = board_key(plan, shot, root, cache)
        if shot.get("take"):
            row["origin_key"] = origin_key(plan, shot, root, cache)
        row["input_key"] = fingerprint(plan, shot, root, cache)
        if pilot_group(shot):
            row["member_key"] = member_key(plan, shot, root, cache)
            try:
                row["pilot_key"] = pilot_key(plan, shot, root, cache)
            except ValueError as exc:
                row["pilot_pending"] = str(exc)
        if row["observed"]:
            row["review_key"] = fingerprint(plan, shot, root, cache, True)
            row["current"] = (row["verdict"] == "accepted" and not shot.get("recheck_join")
                              and shot["take_review"].get("review_key") == row["review_key"])
        row["notices"] = notices(plan, shots, shot, root)
        if row["notices"]:
            row["next"] = row["notices"][0]["fa" if plan.get("language", "").startswith("fa") else "message"]
        rows.append(row)
    result = {"scope": plan.get("workflow", {}).get("scope", "plan"), "shots": rows}
    if all(s.get("take") for s in plan["shots"]):
        if len(shots) == len(plan["shots"]):
            try:
                check(plan, shots, root, "assemble")
            except (ValueError, KeyError, TypeError, OSError) as exc:
                result["assembly"] = {"ready": False, "reason": str(exc)}
            else:
                result["assembly"] = {"ready": True}
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", type=Path)
    parser.add_argument("action", choices=("inspect", *LIMITS["film"]))
    parser.add_argument("--shot")
    args = parser.parse_args()
    path = args.plan.resolve()
    if args.action in {"design", "board"}:
        plan = json.loads(path.read_text(encoding="utf-8-sig"), object_pairs_hook=unique_object)
        shots = []
    else:
        from production import verified_plan
        plan, shots, _ = verified_plan(path, sid=args.shot if args.action != "assemble" else None)
    result = report(plan, shots, path.parent) if args.action == "inspect" else check(
        plan, shots, path.parent, args.action, args.shot)
    print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    try:
        main()
    except (ValueError, KeyError, TypeError, OSError, AttributeError) as error:
        sys.exit(f"Workflow: {error}")
