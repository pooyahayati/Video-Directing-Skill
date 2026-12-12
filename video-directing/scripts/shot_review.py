"""Editorial consistency checks for one offline handoff (no media decoding)."""
from hashlib import sha256
import math
import re

from bank import scene_words


def digest(path):
    checksum = sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            checksum.update(chunk)
    return checksum.hexdigest()


def formatted_time(value, fa):
    text = str(value).removesuffix(".0")
    return text.translate(str.maketrans("0123456789.", "۰۱۲۳۴۵۶۷۸۹٫")) if fa else text


def cut_instruction(text, actual, language):
    """Expand only the trim marker. Never interpolate unrelated user prose."""
    if not actual:
        if "{trim}" in text:
            raise ValueError("the trim marker needs an observed source range")
        return text
    fa = language.lower().split("-")[0] == "fa"
    start, stop = [formatted_time(t, fa) for t in actual]
    trim = (f"از ثانیهٔ {start} تا پیش از {stop}" if fa else f"from {start} s up to but excluding {stop} s")
    if re.search(r"\d+(?:[.٫]\d+)?\s*(?:seconds?|s|ثانیه)?\s*(?:تا|to|–|-)\s*(?:پیش از\s*)?\d", text, re.I):
        raise ValueError("replace the hand-written source interval with {trim} to keep the instruction in sync")
    if "{trim}" in text:
        return text.replace("{trim}", trim)
    return text + ("\nبرش از منبع، " if fa else "\nSource trim, ") + trim + "."


def frames_between(start, stop, fps):
    # Count frame starts in [start, stop), including exact boundaries only at entry.
    return math.ceil(stop * fps - 1e-7) - math.ceil(start * fps - 1e-7)


def check_hold(packet, delivery):
    endpoint = packet.get("endpoint")
    if not endpoint:
        return
    frames = endpoint.get("min_frames", 1)
    if type(frames) is not int or frames < 1:
        raise ValueError("min_frames must be a positive whole frame count")
    fps = delivery.get("fps")
    if not fps:
        if "min_frames" in endpoint:
            raise ValueError("set delivery fps before specifying an endpoint frame count")
        return
    start, end = packet["edit_range_s"]
    left, right = packet["planned_source_range_s"]
    # The unretimed interval maps to the timeline. A retime needs an explicit landing.
    landing = start + (endpoint["at_s"] - left) * (end - start) / (right - left)
    if packet.get("retime_note"):
        landing = endpoint.get("timeline_at_s")
        if type(landing) not in (int, float) or not start <= landing < end:
            raise ValueError("map the retimed landing to timeline_at_s inside the edit")
    if frames_between(landing, end, fps) < frames:
        raise ValueError(f"the endpoint needs {frames} displayed frame(s) before the cut")


def check_timeline(packets, delivery, scope):
    if scope not in ("full", "partial"):
        raise ValueError("timeline_scope must be full or partial")
    end = 0
    for i, shot in enumerate(packets):
        start, stop = shot["edit_range_s"]
        sid = shot["shot_id"]
        join = shot["join"]
        if i or scope == "full":
            delta = start - end
            for key, amount in (("gap_s", max(0, delta)), ("overlap_s", max(0, -delta))):
                value = join.get(key, 0)
                if type(value) not in (int, float) or value < 0 or not math.isclose(value, amount, abs_tol=1e-6):
                    raise ValueError(f"{sid}: unexpected {key} at {start:g}s. Repair the cut or declare {amount:g}s and explain it in join.note")
        end = max(end, stop)
    if scope == "full" and not math.isclose(end, delivery["duration_s"], abs_tol=1e-6):
        raise ValueError("timeline ends before delivery. Complete the cut or mark a partial revision")


def review_take(packet, assets, root, hashes):
    actual = packet.get("source_range_s")
    review = packet.get("take_review")
    if not actual:
        if review is not None:
            raise ValueError("clear old take_review when removing a take")
        return
    path = root / assets[packet["take"]]["file"]
    with path.open("rb") as stream:
        signature = stream.read(12)
    if signature.startswith((b"\x89PNG", b"\xff\xd8\xff", b"GIF8")) or signature[8:] == b"WEBP":
        raise ValueError("a still is not a time-based take. Use a still as an edit input")
    if path.suffix.lower() in {".png", ".jpg", ".jpeg", ".gif", ".webp", ".avif", ".tif", ".tiff", ".svg", ".bmp", ".heic"}:
        raise ValueError("a still is not a time-based take. Use a still as an edit input")
    packet["review_status"] = "unverified"
    if review is None:
        return
    if not isinstance(review, dict) or not isinstance(review.get("observation"), str) or not review["observation"].strip():
        raise ValueError("take_review needs an observation of the event in the actual cut")
    window = review.get("evidence_s")
    if (not isinstance(window, list) or len(window) != 2 or
            not all(type(t) in (float, int) and math.isfinite(t) for t in window) or not 0 <= window[0] < window[1]):
        raise ValueError("take_review needs a positive evidence_s interval")
    if path not in hashes:
        hashes[path] = digest(path)
    matches = (review.get("take") == packet["take"] and review.get("source_range_s") == actual
               and review.get("sha256") == hashes[path] and actual[0] <= window[0] < window[1] <= actual[1])
    packet["review_status"] = "observed" if matches else "recheck"
    if not matches:
        # Keep history in the editable record only, away from copyable instructions.
        packet.pop("take_review")


def check_audio(packet):
    native = (packet.get("direction") or {}).get("native_audio")
    mode = packet.get("audio_mode")
    if mode is not None and mode not in {"silent", "post", "native", "mixed"}:
        raise ValueError("audio_mode must be silent, post, native or mixed")
    quiet = re.search(r"^(?:silent|silence|no audio|mute|بی صدا|سکوت کامل)(?:$|\s)|"
                      r"\b(?:no native|native audio disabled|mute generated|خاموش کن)\b",
                      scene_words(packet["audio"]))
    if native and (mode in ("silent", "post") or (not mode and quiet)):
        raise ValueError("native_audio conflicts with the silent or post-only sound decision")
    if mode in ("native", "mixed") and re.search(
            r"\b(?:native audio disabled|no native audio|silent throughout|سکوت کامل)\b", scene_words(packet["audio"])):
        raise ValueError("native_audio conflicts with the silent or post-only sound decision")
    if mode in ("native", "mixed") and not native:
        raise ValueError("supply the requested native_audio cue")
    if mode == "silent" and any(item["role"] == "audio_reference" for item in packet["resources"]):
        raise ValueError("an audio_reference needs an explicit sound or timing route")


def check_locked_event(event, action, beat, kept, edit, fps):
    """Catch conflicting screen directions in a locked gesture, not lighting or actor anatomy."""
    if not isinstance(event, dict) or any(not isinstance(event.get(k), str) or not event[k].strip()
                                          for k in ("subject", "action", "target")):
        raise ValueError("describe the locked event subject, action and target")
    side = event.get("screen_side")
    if side is not None:
        if side not in ("left", "right"):
            raise ValueError("screen_side must be left or right")
        opposite = "left" if side == "right" else "right"
        fa = "چپ" if opposite == "left" else "راست"
        text = scene_words(action)
        if re.search(rf"\b(?:(?:turns?|looks?|shifts?|moves?|flicks?|travels?|glides?|rotates?|toward|towards|faces?)"
                     rf"(?:\s+(?:a little|slightly|to|the|screen|frame|towards?)){{0,5}}\s+{opposite}(?:ward)?|"
                     rf"(?:to|toward|towards) (?:the )?(?:screen )?{opposite}|به (?:سمت )?{fa})\b", text):
            raise ValueError("locked action conflicts with the approved screen direction")
    if beat:
        a, b = beat
        if a < kept[0] or b > kept[1]:
            raise ValueError("keep the entire locked action beat inside the planned cut or split its handles")
        if fps:
            scale = (edit[1] - edit[0]) / (kept[1] - kept[0])
            first, last = (edit[0] + (p - kept[0]) * scale for p in (a, b))
            if frames_between(first, last, fps) < 1:
                raise ValueError("the locked action must have a displayed frame")
