"""Present validated production records as an offline, localized handoff."""
from html import escape
import json
import os
from pathlib import Path
import re
from string import Template
from urllib.parse import quote

from shot_review import formatted_time
from workflow import fingerprint, notices as shot_notices


# One dictionary keeps operator labels together for a new translation.
LABELS = {
    "mark_protection": ("Original detail to preserve", "جزئیات اصلی که باید حفظ شود"),
    "verdict": ("Take decision", "نتیجهٔ بازبینی"),
    "accepted": ("Accepted", "پذیرفته شده"),
    "revise": ("Needs changes", "نیازمند اصلاح"),
    "rejected": ("Rejected", "رد شده"),
    "preserve": ("Keep in transfer", "هنگام تبدیل حفظ شود"),
    "change": ("Replace in transfer", "هنگام تبدیل تغییر کند"),
    "evidence": ("Contact, occlusion, exit", "تماس، پوشیدگی و خروج"),
    "manual_board": ("Compare this board manually. No editable board is linked.", "این طرح را دستی مقایسه کن. دادهٔ قابل ویرایش استوری‌بورد پیوند ندارد."),
    "project": ("Editable project · reopen this file", "پروندهٔ قابل ویرایش پروژه را از اینجا باز کن"),
    "move": ("Move the whole project folder or extract its ZIP first. Each shot record describes one shot only.", "برای انتقال، کل پوشه را بردار یا بسته را از حالت فشرده خارج کن. دادهٔ هر نما فقط برای همان نماست."),
    "observed": ("Recorded take check", "مشاهدهٔ ثبت‌شدهٔ برداشت"),
    "unverified": ("Review the visible result of this trim", "نتیجهٔ تصویری این برش را بازبینی کن"),
    "recheck": ("Cut or evidence changed. Check the visible event again before use.", "برش یا شواهد تغییر کرده است. پیش از استفاده، اتفاق اصلی را دوباره در تصویر بررسی کن."),
    "recheck_join": ("Check the join and sound against the changed cut", "اتصال و صدا را با برش تغییریافته دوباره بررسی کن"),
    "table": ("Sequence and shot table", "جدول سکانس‌ها و نماها"),
    "cards": ("Shot instructions", "دستور اجرای هر نما"),
    "sequence": ("Sequence", "سکانس"), "shot": ("Shot", "نما"), "method": ("Method", "روش ساخت"),
    "raw": ("Generate (s)", "مدت تولید (ثانیه)"), "planned": ("Planned source in/out (s)", "بازهٔ پیشنهادی از منبع"),
    "actual": ("Reviewed source in/out (s)", "بازهٔ بازبینی‌شده از منبع"),
    "edit": ("Length · timeline (s)", "مدت · جایگاه در تدوین"), "resources": ("Resources", "منابع"),
    "why": ("Why this method", "دلیل روش ساخت"), "join": ("Continuity", "اتصال نماها"),
    "first": ("First look", "نگاه اول"), "competes": ("Distraction", "مزاحم"), "next_look": ("Next look", "نگاه بعدی"),
    "empty": ("Leave empty", "خالی بگذار"), "sound": ("Sound", "صدا"), "tool": ("Tool and settings", "ابزار و تنظیمات"),
    "checktake": ("Check the result", "معیار بازبینی"), "next": ("Your next step", "قدم بعدی"),
    "proof": ("First trial", "اولین آزمون"), "boardlink": ("Open the picture storyboard", "باز کردن استوری‌بورد تصویری"),
    "prompt": ("Paste into the generator", "متن برای کادر پرامپت ابزار"), "instruction": ("Operator instruction", "دستور تدوین یا ضبط"),
    "uploads": ("Attach these files to the named slots", "این فایل‌ها را در جایگاه مشخص‌شده بگذار"),
    "no_uploads": ("This shot needs no uploads.", "این نما به بارگذاری فایل نیاز ندارد."),
    "work_files": ("Files for the recording or edit", "فایل‌های لازم برای ضبط یا تدوین"),
    "support": ("Other material and its purpose", "سایر منابع و کاربردشان"),
    "keep": ("Use in the edit", "مدت استفاده در تدوین"), "settings": ("Choose in your tool", "در ابزار خود انتخاب کن"),
    "draft_prompt": ("Motion prompt for after the input is ready", "پرامپت حرکت برای زمانی که ورودی آماده شد"),
    "notes": ("Director’s notes and timed record", "یادداشت‌های کارگردان و برنامهٔ زمان‌بندی"),
    "json": ("Timing for this shot only (JSON)", "برنامهٔ زمان‌دار همین نما"), "techniques": ("Techniques", "انتخاب‌های کارگردانی"),
    "copy": ("Copy", "کپی"), "done": ("Copied", "کپی شد"), "selected": ("Text selected; copy it", "متن انتخاب شد؛ کپی کن"),
    "waiting": ("Needed before this shot", "پیش از اجرای این نما لازم است"), "ready": ("Inputs ready", "ورودی‌ها آماده‌اند"),
    "pending": ("Pending", "در انتظار"), "none": ("None", "ندارد"), "unreviewed": ("Awaiting take review", "پس از بازبینی برداشت"),
    "first_frame": ("Opening frame", "قاب آغاز"), "last_frame": ("Ending frame", "قاب پایان"), "keyframe": ("Timed frame", "قاب میانی"),
    "source": ("Source", "منبع تدوین یا ضبط"), "board": ("Board only", "برای استوری‌بورد"),
    "check": ("Visual check only", "فقط برای تطبیق"), "post": ("Post-production", "در تدوین"),
    "image_reference": ("Image reference", "مرجع تصویری"), "video_reference": ("Motion reference", "مرجع حرکتی"),
    "audio_reference": ("Audio reference", "مرجع صوتی"), "video_input": ("Input clip", "ویدیوی ورودی"),
    "landing": ("Required landing", "وضعیت پایانی لازم"), "take": ("Selected take", "برداشت انتخاب‌شده"),
    "new_still": ("Prompt for the missing still", "پرامپت عکس موردنیاز"), "retime": ("Playback timing", "تغییر سرعت"),
    "text-to-video": ("Text to video", "تولید از متن"), "image-to-video": ("Animate an opening image", "متحرک‌سازی عکس آغاز"),
    "first-last": ("First and last frames", "قاب آغاز و پایان"), "last-frame": ("Ending frame", "هدایت با قاب پایان"),
    "keyframes": ("Guided keyframes", "هدایت با قاب‌های کلیدی"), "reference-to-video": ("Generate with references", "تولید با مرجع"),
    "video-edit": ("Transform a source clip", "تغییر برداشت موجود"), "extend": ("Extend a clip", "ادامهٔ برداشت"),
    "footage": ("Use existing footage", "استفاده از ویدیوی موجود"), "capture": ("Record a pickup", "ضبط نمای تکمیلی"),
    "animation": ("Animate a scene", "پویانمایی صحنه"),
    "motion_instruction": ("Build and render", "ساخت و رندر"),
    "engine": ("Engine", "موتور"),
    "subject": ("Moving subject", "سوژهٔ متحرک"),
    "trigger": ("Trigger", "محرک"),
    "response": ("Visible response", "واکنش دیدنی"),
    "cue_s": ("Moment in the cut", "لحظه در تدوین"),
    "camera_move": ("Camera", "دوربین"),
    "light_change": ("Light", "نور"),
    "edit_method": ("Edit or composite", "تدوین یا ترکیب تصویر"), "seconds": ("seconds", "ثانیه"),
}


def asset_link(root, output_dir, relative, label=None):
    target = (root / relative).resolve()
    try:
        href = quote(Path(os.path.relpath(target, output_dir)).as_posix(), safe="/")
    except ValueError:  # Moving output to a different Windows drive.
        href = target.as_uri()
    name = escape(label) if label else f'<bdi><code>{escape(relative)}</code></bdi>'
    return f'<a href="{escape(href, quote=True)}">{name}</a>'


def render(plan, packets, root, output_dir, source=None):
    lang = plan.get("language", "en")
    prompt_lang = plan.get("prompt_language", "en")
    if not all(isinstance(s, str) and re.fullmatch(r"[a-zA-Z0-9-]+", s) for s in (lang, prompt_lang)):
        raise ValueError("invalid language tag")
    fa = lang.lower().split("-")[0] == "fa"
    direction = plan.get("directionality", "rtl" if fa else "ltr")
    if direction not in {"rtl", "ltr", "auto"}:
        raise ValueError("invalid writing direction")
    labels = {key: pair[int(fa)] for key, pair in LABELS.items()}
    for key, value in plan.get("labels", {}).items():
        if key not in labels or not isinstance(value, str) or not value.strip():
            raise ValueError(f"invalid translated label: {key}")
        labels[key] = value
    def label(key):
        return escape(labels[key], quote=True)
    def num(value):
        return formatted_time(round(value, 9), fa)
    def span(times):
        return (" تا " if fa else " – ").join(num(t) for t in times) if times else "—"
    def note(key, message):
        return f'<p><b>{label(key)}</b> · {message}</p>'
    def copy_block(key, value, block_id, language, code=False):
        align = "ltr" if code else "auto"
        return (f'<h3>{label(key)}</h3><button type="button" data-copy="{block_id}" data-done="{label("done")}" '
                f'data-selected="{label("selected")}">{label("copy")}</button>'
                f'<pre id="{block_id}" dir="{align}" lang="{language}" class="{"json" if code else "text"}">{escape(value)}</pre>')
    def resource(item, details):
        role = item["role"]
        destination = f'<bdi>{escape(item["slot"])}</bdi>' if item["slot"] else label(role)
        desc = asset_link(root, output_dir, item["file"]) if "file" in item else f'<span class="pending">{label("pending")} · {escape(item["asset"])}</span>'
        timing = f' · {num(item["at_s"])} {label("seconds")}' if "at_s" in item else ""
        result = f"{destination}{timing} · {desc}"
        if details:
            result += " · " + escape(item["purpose"])
            if item.get("request"):
                result += " · " + escape(item["request"])
            if item.get("still_prompt"):
                result += note("new_still", f'<bdi>{escape(item["still_prompt"])}</bdi>')
        return result

    def resource_list(items):
        return '<ul class="assets">' + ''.join(f'<li>{resource(item, True)}</li>' for item in items) + '</ul>'

    rows, cards = [], []
    review_cache = {}
    columns = ("sequence", "shot", "method", "raw", "planned", "actual", "edit", "resources")
    intro = []
    if plan.get("brief"):
        intro.append(f'<p>{escape(plan["brief"])}</p>')
    if plan.get("storyboard_file"):
        intro.append(f'<p>{asset_link(root, output_dir, plan["storyboard_file"], labels["boardlink"])}</p>')
        if not plan.get("storyboard_plan"):
            intro.append('<p class="pending">' + label("manual_board") + '</p>')
    if source:
        intro.append(f'<p>{asset_link(root, output_dir, source, labels["project"])} · {label("move")}</p>')
    if plan.get("proof"):
        intro.append('<div class="info">'+note("proof", escape(plan["proof"]))+'</div>')
    for i, shot in enumerate(packets, 1):
        block_id = f"shot-{i}"
        title = f'<bdi><code>{escape(shot["shot_id"])}</code></bdi> · {escape(shot["title"])}'
        sequence = f'<bdi>{escape(shot["sequence_id"])}</bdi> · {escape(shot["sequence_title"])}'
        method = label("edit_method" if shot["method"] == "edit" else shot["method"])
        resources = shot["resources"]
        short = "<br>".join(resource(item, False) for item in resources) or label("none")
        tool = shot["tool_profile"]
        review_only = {"board", "check", "post"} if tool else {"board", "check"}
        missing = [item for item in resources if "file" not in item and (item["role"] not in review_only
                   or item.get("asset_role") == "target" and shot.get("transfer"))]
        edit = shot["edit_range_s"]
        placed = num(edit[1]-edit[0]) + " · " + span(edit)
        reviewed = span(shot.get("source_range_s")) if shot.get("source_range_s") is not None else label("unreviewed")
        issues = shot_notices(plan, packets, shot, root)
        notices = [escape(row["fa" if fa else "message"]) for row in issues]
        if shot.get("review_status") in ("recheck", "unverified"):
            notices.append(label(shot["review_status"]))
        if "workflow" in plan:
            verdict = shot.get("take_review", {}).get("verdict")
            if verdict == "accepted" and shot.get("review_status") == "observed":
                current = fingerprint(plan, shot, root, review_cache, True)
                if current != shot["take_review"].get("review_key"):
                    notices.append(label("verdict") + " · " + label("recheck"))
            if verdict != "accepted":
                notices.append(label("verdict") + " · " + label(verdict if verdict in ("revise", "rejected") else "pending"))
        if shot.get("recheck_join"):
            notices.append(label("recheck_join"))
        caution = " · ".join(notices)
        if caution:
            reviewed += '<br><span class="pending">' + caution + '</span>'
        row = [sequence, f'<a href="#{block_id}">{title}</a>', method,
               num(shot["generation_duration_s"]) if shot["tool_profile"] else "—",
               span(shot.get("planned_source_range_s")), reviewed, placed, short]
        rows.append('<tr>'+''.join(f'<td>{cell}</td>' for cell in row)+'</tr>')
        content = []
        if "exact_marks" in shot.get("locks", []):
            content.append(note("mark_protection", escape(shot["mark_protection"])))
        if tr := shot.get("transfer"):
            for name in ("preserve", "change"):
                content.append(note(name, escape(tr[name])))
            content.append(note("evidence", " · ".join(escape(tr[k]) for k in ("contact", "occlusion", "exit"))))
        for issue in issues:
            message = escape(issue["fa" if fa else "message"])
            detail = ('<br><bdi dir="ltr">' + escape(issue["message"]) + '</bdi>') if fa and issue["kind"] in {"hold", "direction"} else ""
            content.append(f'<div class="info pending" data-notice="{issue["kind"]}">{message}{detail}</div>')
        if notices[len(issues):]:
            content.append('<div class="info pending">' + " · ".join(notices[len(issues):]) + '</div>')
        if effect := shot.get("technique_effect"):
            if isinstance(effect, dict) and isinstance(effect.get("witness"), str):
                content.append(note("checktake", escape(effect["witness"])))
        if shot.get("review_status") == "observed":
            content.append(note("observed", escape(shot["take_review"]["observation"])))
        if missing:
            requests = " · ".join(escape(item["request"]) for item in missing)
            content.append('<div class="info pending">' + note("waiting", requests) + '</div>')
        text_label = "instruction"
        if shot["method"] == "animation":
            text_label = "motion_instruction"
            motion = shot["performance"]
            for field in ("engine", "subject", "trigger", "response", "camera", "light"):
                key = {"camera": "camera_move", "light": "light_change"}.get(field, field)
                content.append(note(key, escape(motion[field])))
            content.append(note("cue_s", num(motion["cue_s"]) + " " + label("seconds")))
        if tool:
            text_label = "draft_prompt" if missing or issues else "prompt"
            content.append(note("settings", f'<bdi>{escape(tool["label"])}</bdi> · {escape(tool["settings"])}'))
            content.append(note("raw", num(shot["generation_duration_s"])))
        working = [item for item in resources if (item["slot"] if tool else item["role"] in {"source", "post"})]
        supporting = [item for item in resources if item not in working]
        if working:
            content.append(f'<h3>{label("uploads" if tool else "work_files")}</h3>' + resource_list(working))
        elif tool:
            content.append(f'<p>{label("no_uploads")}</p>')
        if shot["empty_slots"]:
            content.append(note("empty", " · ".join(f'<bdi>{escape(s)}</bdi>' for s in shot["empty_slots"])))
        content.append(copy_block(text_label, shot["operator_text"], block_id+"-text", prompt_lang if tool else lang))
        content.append(note("keep", num(edit[1]-edit[0]) + " " + label("seconds")))
        if shot.get("planned_source_range_s"):
            content.append(note("planned", span(shot["planned_source_range_s"])))
        content.append(note("checktake", escape(shot["acceptance"])))
        content.append(note("sound", escape(shot["audio"])))
        if supporting:
            content.append(f'<h3>{label("support")}</h3>' + resource_list(supporting))
        content.append('<div class="info">' + note("next", (notices[0] if notices else escape(shot["next"]))) + '</div>')
        content.append(f'<details class="direction"><summary>{label("notes")}</summary>')
        content.extend([note("why", escape(shot["method_reason"])), note("join", escape(shot["join"]["note"]))])
        if "attention" in shot:
            for key, title_key in (("first", "first"), ("competes", "competes"), ("next", "next_look")):
                content.append(note(title_key, escape(shot["attention"][key])))
        if shot.get("technique_effect", {}).get("witness"):
            content.append(note("checktake", escape(shot["technique_effect"]["witness"])))
        if shot.get("endpoint"):
            content.append(note("landing", num(shot["endpoint"]["at_s"]) + " · " + escape(shot["endpoint"]["reason"])))
        if shot.get("take"):
            content.append(note("take",asset_link(root, output_dir, plan["assets"][shot["take"]]["file"])+" · "+span(shot["source_range_s"])))
        if shot.get("retime_note"):
            content.append(note("retime",escape(shot["retime_note"])))
        export = {**shot, "kind": "directing_plan", "scope": "shot", "delivery": plan["delivery"]}
        export.pop("instruction", None)
        content.append(copy_block("json",json.dumps(export,ensure_ascii=False,indent=2),block_id+"-json","en",True))
        choices = " · ".join(f'<code dir="ltr">{escape(cid)}</code>' for cid in shot["technique_ids"])
        if shot.get("technique_reason"):
            choices += " · " + escape(shot["technique_reason"])
        content.append(note("techniques", choices))
        content.append('</details>')
        status = label("waiting") if missing else (caution or label("ready"))
        cards.append(f'<details class="shot" id="{block_id}"><summary>{title} · <small>{method} · {status}</small></summary><div class="body">{"".join(content)}</div></details>')
    delivery = plan["delivery"]
    format_text = (f'<bdi dir="ltr">{escape(delivery["aspect_ratio"])}</bdi> · <bdi>{escape(delivery["size"])}</bdi> · '
                   f'{num(delivery["duration_s"])} {label("seconds")}')
    template = (Path(__file__).resolve().parents[1] / "assets" / "production-page.html").read_text(encoding="utf-8")
    return Template(template).substitute(language=lang,direction=direction,title=escape(plan["title"]),format=format_text,
                                         intro="".join(intro),table_heading=label("table"),cards_heading=label("cards"),
                                         head="".join(f'<th scope="col">{label(col)}</th>' for col in columns),
                                         rows="".join(rows),cards="".join(cards))
