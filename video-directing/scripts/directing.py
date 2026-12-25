"""Shared photographic constraints and local shot-specific cue adaptation."""
import json
import math
from pathlib import Path
import re
from string import Formatter

TRAVEL = frozenset("""handheld-camera gimbal-tracking steadicam-tracking pan tilt dolly-in dolly-out
truck-or-slide tracking-shot orbit-shot crane-shot dolly-zoom whip-pan
low-rise-reveal pursuit-lag brake-on-detail""".split())
SCORE = frozenset({"audio-ducking", "music-spotting", "cut-to-the-beat", "music-led-structure"})
SOUND = SCORE | {"j-cut", "l-cut", "ambience", "sound-perspective", "foley", "room-tone",
                 "production-sound", "sound-design", "voice-over", "dubbing", "lip-sync", "spatial-audio"}
EXCLUDES = {"camera": TRAVEL, "focus": {"rack-focus", "dolly-zoom"}, "music": SCORE, "audio": SOUND,
            "no_slideshow": {"ken-burns-effect"}, "exact_marks": set(), "free_only": set()}
# Positive locks, not isolated words such as "still", "silent character" or "focus".
SEARCH_EXCLUDES = {**EXCLUDES, "no_audio_lead": {"j-cut"}, "simultaneous_views": {"cross-cutting"},
                   "shared_frame": {"split-screen", "picture-in-picture"}, "incoming_sound": {"l-cut"},
                   "tall_screen": {"landscape-16-9", "square-1-1", "portrait-4-5"}}
LOCKS = {
    "exact_marks": r"(?:keep|preserve|protect) (?:the )?(?:engraving|hallmark|inscription) (?:exact|unchanged|intact)|(?:حکاکی|نوشته|نشان) (?:اصلا )?(?:عوض نشه|تغییر نکند|تغییر نکنه|دست نخورده بماند|ثابت بمونه)",
    "free_only": r"free only|no paid tools|without paying|(?:ابزار|سرویس) پولی استفاده نکن|فقط (?:ابزار )?رایگان|بدون هزینه",
    "camera": r"fixed (?:frame|shot|camera)|camera (?:never moves|cannot move|should stay still)|stationary frame|no camera travel|بدون تکان دادن دوربین|دوربین رو تکون نده|دوربین نباید بچرخه|locked (?:off |overhead )?(?:camera|frame|shot|close up)|lock the (?:camera|close up|entire illustrated frame)|static (?:frame|camera|shot)|camera (?:is |stays |must stay )?(?:fixed|still|locked|static|stationary)|keep (?:the )?camera still|stationary camera|no camera (?:move|motion|movement)|without moving (?:the )?camera|camera (?:must not|mustn t|shouldn t|cannot|can t|doesn t) move|دوربین (?:اصلا )?(?:ثابت(?:ه|ی)?|تکون نخوره|تکان نخورد|نباید (?:حرکت|تکان|تکون))|قاب ثابت|کادر ثابت|بدون حرکت دوربین",
    "focus": r"(?:fixed|locked|constant) focus|no refocus|do not refocus|keep (?:the )?focus fixed|no (?:focus (?:change|shift|pull)|rack focus|change in focus)|without (?:changing|shifting|pulling) focus|focus (?:locked|stays fixed|must stay fixed|cannot change)|(?:فوکوس|وضوح) (?:ثابت|تغییر نکند|تغییر نکنه|عوض نشه|نباید تغییر)|بدون تغییر (?:فوکوس|وضوح)",
    "music": r"(?:no|without) (?:any )?(?:music|score)|بدون (?:موسیقی|آهنگ|موزیک)|موسیقی (?:نداشته|نذار|نمی خوام)",
    "audio": r"no (?:audio|sound(?: at all)?)|without (?:any )?(?:audio|sound)|completely silent|silent film|بی صدا|سکوت کامل|با سکوت|صامت|بدون (?:هیچ )?صدا",
}


def locks_in(words):
    result = {k for k, pattern in LOCKS.items() if re.search(r"\b(?:" + pattern + r")\b", words)}
    if re.search(r"\b(?:no camera (?:or|and) focus (?:movement|change)|دوربین و فوکوس ثابت)\b", words):
        result.update(("camera", "focus"))
    if re.search(r"\b(?:no (?:slides|slide ?show|ken burns)|(?:not a|without a|avoid a|looks like a) slide ?show|"
                 r"اسلایدی (?:نباشه|نشه|نباشد|نمی ?خوام)|نه (?:فقط متحرک سازی )?اسلایدی|"
                 r"اسلاید شو نمی خوام|پاورپوینتی نباشه)\b", words):
        result.add("no_slideshow")
    alternatives = {
        "camera": (r"دوربین (?:به هیچ وجه |اصلا )?(?:جابجا|جا به جا|جابه جا|حرکت) نشه|دوربین حرکت نکنه|"
                   r"(?:دوربین|قاب|کادر) (?:را |رو |هم |حتما |کاملا |باید |بایستی |همچنان |اصلا |همون جا )*"
                   r"(?:ثابت(?: نگه دار| بمونه| بماند)?|تکون نخوره|تکان نخورد|تکون نده|تکان نده|حرکت نده)|"
                   r"بدون (?:حرکت|جابجایی|تغییر) (?:قاب|کادر|دوربین)"),
        "audio": r"هیچ صدایی (?:نمی خوام|نباشه|نذار)|صدا (?:نمی خوام|نذار|قطع باشه)",
        "music": r"هیچ (?:آهنگی|موزیکی|موسیقی ای) (?:نمی خوام|نباشه|نذار)|(?:آهنگ|موزیک) نذار",
        "exact_marks": r"(?:لوگو|حکاکی|نوشته|نشان|آرم) (?:رو |را )?(?:دست نخوره|دست نزن|عوض نکن|تغییر نده|ثابت بمونه)",
        "free_only": r"هیچ پولی نمی خوام بدم|پول نمی دم|رایگان باشه|هزینه نداشته باشه|بدون پرداخت",
        "focus": r"فوکوس (?:جابه جا|جابجا|جا به جا|عوض) نشه",
    }
    result.update(k for k, rule in alternatives.items() if re.search(r"\b(?:" + rule + r")\b", words))
    # Do not let a negated incoming sound become a J-cut recommendation.
    if re.search(r"\b(?:do not|don t|without|must not|mustn t|never|نباید|نمی خوام)\b.{0,65}"
                 r"\b(?:ahead|early|before|زودتر|پیش از|قبل از)\b", words):
        if re.search(r"\b(?:audio|sound|music|voice|صدا|صدای|آهنگ|موسیقی)\b", words):
            result.add("no_audio_lead")
    if (re.search(r"\b(?:upright|tall|vertical|عمودی|قدی)\b", words)
            and re.search(r"\b(?:fill|fills|full screen|top to bottom|no black bars|پر بشه|تمام صفحه|از بالا تا پایین)\b", words)):
        result.add("tall_screen")
    if re.search(r"\b(?:side by side|next to each other|split screen|کنار هم|بغل هم|در یک قاب)\b", words):
        result.add("simultaneous_views")
    if re.search(r"\b(?:one (?:continuous |single )?(?:frame|shared shot)|single (?:wide )?frame|"
                 r"در یک قاب|توی یک قاب|در یک نمای پیوسته|یه قاب مشترک)\b", words):
        result.add("shared_frame")
    if sound_bridge(words, result) == "incoming":
        result.add("incoming_sound")
    return result


def sound_bridge(words, locks):
    """Distinguish a source heard in advance from the outgoing source that carries over."""
    if "no_audio_lead" in locks:
        return "outgoing"
    if re.search(r"\b(?:sound|voice|noise|applause|music|footsteps|hear|heard|audio|صدا|صدای|آهنگ|بشنویم|می شنویم)\b", words):
        if re.search(r"\b(?:sound of the next|next (?:scene|place|shot|location|room)|"
                     r"next sound|next voice|next audio|upcoming scene|not yet see|haven t seen yet|صدا[ی]? (?:صحنه|نمای|محل) بعد|"
                     r"از صدای|هنوز تصویر)\b", words):
            if re.search(r"\b(?:tells|signals|before|foreshadows|still looking|still see|"
                         r"previous picture|previous shot is still|not yet|anticipate|پیش از|قبل|زودتر|هنوز|بفهمیم|خبر بده)\b", words):
                return "incoming"
    return None


def excluded(locks):
    return set().union(*(SEARCH_EXCLUDES[k] for k in locks))


def check_choices(shot, camera, cut):
    """Check only simultaneous, incompatible choices. All ranges use the final edit clock."""
    ids = shot["technique_ids"]
    if len(set(ids)) != len(ids):
        raise ValueError("duplicate technique ID. Give one choice its own role")
    phases = shot.get("technique_ranges_s", {})
    if not isinstance(phases, dict) or set(phases) - set(ids):
        raise ValueError("technique_ranges_s must refer to selected IDs")
    for span in phases.values():
        if (not isinstance(span, list) or len(span) != 2 or
                not all(type(v) in (float, int) and math.isfinite(v) for v in span)
                or not cut[0] <= span[0] < span[1] <= cut[1]):
            raise ValueError("place each technique range inside the final shot")
    locks = shot.get("locks", [])
    if not isinstance(locks, list) or any(not isinstance(x, str) or x not in EXCLUDES for x in locks):
        raise ValueError("locks accepts camera, focus, music, audio, no_slideshow, free_only and exact_marks")
    conflicts = excluded(locks) & set(ids)
    if conflicts:
        raise ValueError("technique conflicts with approved lock: " + ", ".join(sorted(conflicts)))
    if "locked-off-shot" in ids:
        a, b = phases.get("locked-off-shot", cut)
        for key in TRAVEL.intersection(ids):
            c, d = phases.get(key, cut)
            if a < d and c < b:
                raise ValueError(f"{key} overlaps locked-off-shot. Select one or separate their edit ranges")
    # Prose is a backstop. Explicit phase changes can include a hold after a move.
    if not re.search(r"\b(?:then|until|after|before|once|سپس|بعد|پیش از)\b", camera):
        inferred = locks_in(camera)
        if re.search(r"\bhold (?:a|the) [\w ]{1,40}(?:view|camera|framing)\b", camera) and re.search(r"\b(?:pin|fixed|steady|still|original positions)\b", camera):
            inferred.add("camera")
        continuous = {key for key in ids if phases.get(key, cut) == cut}
        conflict = continuous & excluded(inferred)
        if conflict:
            raise ValueError("camera instruction conflicts with " + ", ".join(sorted(conflict)) +
                             ". Clarify the move or mark its phase")
    if "audio" in locks and shot.get("audio_mode") not in (None, "silent"):
        raise ValueError("audio lock requires silent output")
    if shot.get("audio_mode") == "silent" and SOUND.intersection(ids):
        raise ValueError("silent shot has an audible technique")
    if shot.get("locks") or phases:
        if not str(shot.get("technique_reason") or "").strip():
            raise ValueError("explain the technique choice and its timing")


def direction_issues(shot):
    """Report concrete conflicts without interpreting every word of an artist's prose."""
    direction = shot.get("direction") or shot.get("performance") or {}
    locks = set(shot.get("locks", []))
    text = " ".join((direction.get("camera", ""), shot["operator_text"]))
    words = " " + re.sub(r"[^\w]+", " ", text.casefold()) + " "
    # Protect negative instructions such as 'do not orbit' or 'never replace the logo'.
    active = re.sub(r"\b(?:do not|don t|never|avoid|no|without)\s+(?:a |the )?"
                    r"(?:camera )?(?:orbit|dolly|pan|track|tilt|move|replace|change|rotate|erase)"
                    r"(?:ing|s|ed)?\b", " ", words)
    if "camera" in locks and re.search(
            r"\b(?:orbit(?:s|ing)?|dolly (?:in|out|toward|back)|truck left|whip pan|pan (?:left|right)|"
            r"move the camera|camera (?:circles|rotates|pans|travels)|دوربین (?:می چرخد|را بچرخان|حرکت کند))\b",
            active):
        yield "camera lock conflicts with the requested move"
    if "exact_marks" in locks and re.search(
            r"\b(?:replace|redraw|change|alter|remove|erase|rewrite)\b.{0,34}"
            r"\b(?:letters|mark|hallmark|logo|inscription|engraving|label|lettering)\b|"
            r"(?:لوگو|حکاکی|نوشته) (?:را |رو )?(?:عوض کن|تغییر بده|جایگزین کن)", active):
        yield "exact mark protection conflicts with the prompt"
    if shot.get("audio_mode") == "silent" and re.search(
            r"\b(?:add|include|play|hear)\b.{0,20}\b(?:narration|music|voiceover|dialogue|sound effects)\b", active):
        yield "silent shot contains an explicit sound request"
    transfer = shot.get("transfer") or {}
    anchors = transfer.get("required_phrases", [])
    if not isinstance(anchors, list) or not all(isinstance(s, str) and s.strip() for s in anchors):
        yield "list each required transfer phrase as text"
    else:
        copy = " " + re.sub(r"[^\w]+", " ", shot["operator_text"].casefold()).strip() + " "
        for phrase in anchors:
            token = re.sub(r"[^\w]+", " ", phrase.casefold()).strip()
            if not token or " " + token + " " not in copy:
                yield f"restore the protected phrase in the transfer prompt ({phrase})"
    yield from shot.get("technique_warnings", ())
    if shot.get("direction"):
        light = direction["light"].casefold()
        generic = {"cinematic", "ultra", "realistic", "lighting", "film", "look", "8k", "4k",
                   "beautiful", "quality", "high", "dramatic", "professional", "light", "نور", "سینمایی"}
        if not set(re.findall(r"\w+", light)) - generic:
            yield "name the light source, surface and visible change"
    beat = shot.get("story_beat")
    if beat and shot["edit_range_s"][1] - beat["payoff_s"] + 1e-6 < beat["read_s"]:
        if not str(beat.get("short_hold_reason") or "").strip():
            yield "reading window too short. Reveal earlier, trim later or explain a deliberate flash"
    effect = shot.get("technique_effect")
    if effect is not None:
        if not isinstance(effect, dict) or effect.get("id") not in shot["technique_ids"]:
            yield "bind the intended effect to a selected technique"
        elif not all(isinstance(effect.get(k), str) and effect[k].strip() for k in ("cue", "witness")):
            yield "give the technique a concrete operator cue and visible witness"


def fields(template):
    names = []
    for _, key, spec, conv in Formatter().parse(template):
        if key is not None:
            if not re.fullmatch("[a-z][a-z_]*", key) or spec or conv:
                raise ValueError("only simple named scene roles are allowed")
            names.append(key)
    return names


def load_patterns(directory, entries, unique):
    path = directory.parent / "shot-patterns.json"
    if not path.is_file() and directory.resolve() != Path(__file__).resolve().parents[1] / "references/bank":
        return {}
    data = json.loads(path.read_text(encoding="utf-8-sig"), object_pairs_hook=unique)
    if not isinstance(data, dict) or data.keys() != {"version", "patterns"} or data["version"] != 1:
        raise ValueError("expected shot pattern version 1")
    rows = data["patterns"]
    if not isinstance(rows, dict) or not rows:
        raise ValueError("missing shot patterns")
    required = {"target", "cue", "check", "failure", "repair", "alternative"}
    for key, row in rows.items():
        if key not in entries or not isinstance(row, dict) or set(row) != required or not all(
                isinstance(v, str) and v.strip() for v in row.values()):
            raise ValueError(f"invalid shot pattern {key}")
        other = row["alternative"]
        if (other == key or other not in entries or
                any(row["target"] not in entries[i].targets for i in [key, other])):
            raise ValueError(f"invalid target or alternative for {key}")
        roles = set(fields(row["cue"]))
        if not roles or not fields(row["check"]) or any(
                set(fields(row[n])) - roles for n in ("check", "failure", "repair")):
            raise ValueError(f"inconsistent scene roles on {key}")
    return rows


def bind(patterns, key, values):
    if key not in patterns:
        raise ValueError(f"No binding for {key}. Use show with the intended target and adapt manually")
    row = patterns[key]
    roles = list(dict.fromkeys(fields(row["cue"])))
    if not values:
        return {"id": key, "roles": roles, **row}
    if set(values) != set(roles) or any(not isinstance(v, str) or not v.strip() for v in values.values()):
        raise ValueError(f"{key} needs these scene roles: " + ", ".join(roles))
    return {"id": key, **{name: text.format_map(values) for name, text in row.items()}}
