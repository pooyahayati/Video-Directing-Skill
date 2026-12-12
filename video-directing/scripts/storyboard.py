"""Assemble an offline, self-contained visual storyboard from actual shot panel images."""
import argparse
import base64
import html
import json
import math
import os
from pathlib import Path
import re
import sys
import tempfile
import zlib

from bank import normalized, unique_object


def review_fields(shot):
    """Only material beats need a gaze path or approved action wording."""
    if "attention" in shot:
        attention = shot["attention"]
        keys = {"first", "competes", "next"}
        if not isinstance(attention, dict) or set(attention) != keys:
            raise ValueError("attention needs first, competes and next")
        for key in keys:
            wording(attention, key)
    if "action_cues" in shot:
        groups = shot["action_cues"]
        if (not isinstance(groups, list) or not groups or
                any(not isinstance(group, list) or not group or
                    any(not isinstance(s, str) or not normalized(s) for s in group) for group in groups)):
            raise ValueError("action_cues needs nonempty groups of alternative phrases")


def motion_arrow(coords, aspect, shot_id):
    """A notes-only vector overlay in delivery-frame coordinates, independent of reading direction."""
    if (not isinstance(coords, list) or len(coords) != 4 or
            not all(type(v) in (float, int) and 0 <= v <= 1 for v in coords) or coords[:2] == coords[2:]):
        raise ValueError(f"{shot_id}: arrow needs two distinct [x1, y1, x2, y2] points in 0..1")
    w, h = map(int, aspect.split(":"))
    width, height = 1000*w/max(w, h), 1000*h/max(w, h)
    x, y, end_x, end_y = coords
    dx, dy = (end_x-x)*width, (end_y-y)*height
    angle, length = math.degrees(math.atan2(dy, dx)), math.hypot(dx, dy)
    head = min(29, length/2)
    line = f"M0 0H{length:g}m{-head:g} {-head*.65:g}L{length:g} 0l{-head:g} {head*.65:g}"
    return (f'<svg class="annotation arrow" aria-hidden="true" viewBox="0 0 {width:g} {height:g}">'
            f'<g transform="translate({x*width:g} {y*height:g}) rotate({angle:g})" fill="none" '
            'stroke-linecap="round" stroke-linejoin="round">'
            f'<path d="{line}" stroke="#142233" stroke-width="21"/>'
            f'<path d="{line}" stroke="#ffda59" stroke-width="11"/></g></svg>')


def wording(record, key):
    value = record.get(key)
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"missing or empty {key}")
    return html.escape(value.strip())


def complete_png(data):
    if not data.startswith(b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR"):
        return False
    if not int.from_bytes(data[16:20], "big") or not int.from_bytes(data[20:24], "big"):
        return False
    view = memoryview(data)
    position = 8
    has_pixels = False
    while position + 12 <= len(data):
        size = int.from_bytes(view[position:position + 4], "big")
        kind = data[position + 4:position + 8]
        end = position + 8 + size
        if end + 4 > len(data):
            return False
        checksum = int.from_bytes(view[end:end + 4], "big")
        if zlib.crc32(view[position + 4:end]) != checksum:
            return False
        if kind == b"IDAT" and size:
            has_pixels = True
        if kind == b"IEND":
            return has_pixels and size == 0 and end + 4 == len(data)
        position = end + 4
    return False


def panel_art(root, relative, cache):
    if not isinstance(relative, str) or not relative.strip() or Path(relative).is_absolute():
        raise ValueError("panel file must be a local path relative to the plan")
    path = (root / relative).resolve()
    if not path.is_relative_to(root):
        raise ValueError(f"panel outside the plan folder: {relative}")
    if path not in cache:
        data = path.read_bytes()
        if complete_png(data):
            mime = "image/png"
        elif data.startswith(b"\xff\xd8\xff") and b"\xff\xda" in data and data.rfind(b"\xff\xd9") > data.find(b"\xff\xda"):
            mime = "image/jpeg"
        elif (data.startswith(b"RIFF") and data[8:12] == b"WEBP" and
              20 < int.from_bytes(data[4:8], "little") + 8 <= len(data) and data[12:16] in (b"VP8 ", b"VP8L", b"VP8X")):
            mime = "image/webp"
        else:
            raise ValueError(f"expected a PNG, JPEG or WebP panel: {relative}")
        cache[path] = "data:" + mime + ";base64," + base64.b64encode(data).decode("ascii")
    return cache[path]


def compose(plan_path):
    plan_path = plan_path.resolve()
    plan = json.loads(plan_path.read_text(encoding="utf-8-sig"), object_pairs_hook=unique_object)
    if not isinstance(plan, dict):
        raise ValueError("expected a storyboard plan object")
    title = wording(plan, "title")
    aspect = wording(plan, "delivery_aspect")
    if not re.fullmatch(r"[1-9][0-9]*:[1-9][0-9]*", aspect):
        raise ValueError("delivery_aspect must be a positive width:height such as 9:16")
    lang = plan.get("language", "en")
    direction = plan.get("direction", "auto")
    if not isinstance(lang, str) or not re.fullmatch(r"[a-zA-Z0-9-]+", lang) or direction not in ("auto", "rtl", "ltr"):
        raise ValueError("invalid language or direction")
    persian = lang.lower().split("-")[0] == "fa"
    uses = ({"story": "برای فهم داستان", "compare": "برای تطبیق ظاهر", "upload": "برای بارگذاری در ابزار"}
            if persian else {"story": "Story panel", "compare": "Visual comparison", "upload": "Upload to tool"})
    shots = plan.get("shots")
    if not isinstance(shots, list) or not shots:
        raise ValueError("provide at least one shot")
    seen, cache, sections = set(), {}, []
    previous_start = -1
    for shot in shots:
        if not isinstance(shot, dict):
            raise ValueError("expected a shot object")
        shot_id = wording(shot, "shot_id")
        try:
            review_fields(shot)
        except ValueError as exc:
            raise ValueError(f"{shot_id}: {exc}") from exc
        if shot_id in seen:
            raise ValueError(f"duplicate shot ID: {shot_id}")
        seen.add(shot_id)
        span = shot.get("edit_range_s")
        if not isinstance(span, list) or len(span) != 2 or not all(type(t) in (float, int) and math.isfinite(t) for t in span):
            raise ValueError(f"{shot_id}: provide two finite edit times")
        start, end = span
        if start < 0 or start >= end or start < previous_start:
            raise ValueError(f"{shot_id}: invalid edit interval or shot order")
        previous_start = start
        panels = shot.get("panels")
        if not isinstance(panels, list) or not panels:
            raise ValueError(f"{shot_id}: actual panel pictures required")
        figures = []
        for panel in panels:
            if not isinstance(panel, dict):
                raise ValueError(f"{shot_id}: expected a panel object")
            image = panel_art(plan_path.parent, panel.get("file"), cache)
            alt, label = wording(panel, "alt"), wording(panel, "label")
            use = panel.get("use", "story")
            if not isinstance(use, str) or use not in uses or ("slot" in panel and use != "upload"):
                raise ValueError(f"{shot_id}: use story, compare or upload; a tool slot belongs to an upload")
            purpose = uses[use]
            if use == "upload":
                purpose += f' · <bdi>{wording(panel, "slot")}</bdi>'
            overlay = motion_arrow(panel["arrow"], aspect, shot_id) if "arrow" in panel else ""
            figures.append(f'<figure><button class="panel" type="button" aria-haspopup="dialog"><img src="{image}" alt="{alt}">{overlay}</button>'
                           f'<figcaption class="annotation">{label} · {purpose}</figcaption></figure>')
        time = f"{start:g}–{end:g} s"
        if persian:
            time = f"{start:g} تا {end:g} ثانیه".translate(str.maketrans("0123456789.", "۰۱۲۳۴۵۶۷۸۹٫"))
        notes = [f'<p>{wording(shot, "action")}</p>']
        if "attention" in shot:
            labels = ("نگاه اول", "مزاحم", "نگاه بعدی") if persian else ("First look", "Distraction", "Next look")
            for key, label in zip(("first", "competes", "next"), labels):
                notes.append(f'<p><strong>{label}</strong> · {wording(shot["attention"], key)}</p>')
        for field in ("director_note", "sound_note", "join"):
            if shot.get(field):
                notes.append(f'<p>{wording(shot, field)}</p>')
        sections.append(f'<section><h2 class="annotation"><code dir="ltr">{shot_id}</code> · <bdi>{time}</bdi></h2>'
                        f'<div class="panels">{"".join(figures)}</div><div class="annotation">{"".join(notes)}</div></section>')
    width, height = aspect.split(":")
    pictures, notes_view = ("فقط تصاویر", "یادداشت‌های کارگردان") if persian else ("Pictures only", "Director’s notes")
    close, size, viewer = ("بستن", "اندازهٔ اصلی / جا دادن در صفحه", "نمای بزرگ پنل") if persian else ("Close", "Actual size / fit", "Enlarged panel")
    style = """
*{box-sizing:border-box}body{max-width:76rem;margin:auto;padding:1.5rem;color:#242321;background:#faf9f6;font:17px/1.65 system-ui,Tahoma,sans-serif}
h1,h2{line-height:1.4}main{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,20rem),1fr));gap:1.2rem}
section{min-width:0;background:white;border:1px solid #ccc;padding:1rem}h2{font-size:1.1rem;margin:0 0 .7rem}
.panels{display:flex;flex-wrap:wrap;gap:.55rem}figure{flex:1 1 7rem;min-width:0;margin:0}
img{display:block;width:100%;aspect-ratio:var(--frame);object-fit:contain;background:#ebe9e6}
.panel{display:block;width:100%;padding:0;border:0;background:transparent;cursor:zoom-in}.panel:focus-visible,dialog button:focus-visible{outline:3px solid #ac5a20}
dialog{max-width:96vw;max-height:94vh;box-sizing:border-box;padding:.6rem;border:1px solid #777;background:#fcfaf5;color:#242321}dialog::backdrop{background:#121c1be0}
dialog header{display:flex;align-items:center;gap:.5rem;flex-wrap:wrap;margin-bottom:.5rem}dialog button{font:inherit;cursor:pointer}
.enlarged{max-width:90vw;max-height:78vh;overflow:auto}.enlarged img{width:auto;height:auto;max-width:90vw;max-height:76vh;aspect-ratio:auto}.enlarged.native img{max-width:none;max-height:none}
figcaption{font-size:.92rem;margin:.25rem 0}p{margin:.45rem 0}code,bdi{unicode-bidi:isolate}
.view-choice{accent-color:#296459}.view-choice+label{display:inline-block;padding-block:.3rem;cursor:pointer;margin-inline-end:1rem}
.view-choice:focus-visible+label{outline:2px solid #ac5a20}.view-choice:checked+label{font-weight:bold}
.panel{position:relative}.arrow{position:absolute;inset:0;width:100%;height:100%;pointer-events:none}
#pictures-only:checked~main .annotation,#pictures-only:checked~dialog .annotation{display:none}
body:has(#pictures-only:checked) h1{display:none}
#pictures-only:checked~main{align-items:start;grid-template-columns:minmax(0,1fr)}
#pictures-only:checked~main .panels{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,16rem),1fr))}
@media screen and (max-width:36rem){body{padding:.75rem}section{padding:.55rem}.panels figure{flex-basis:100%}#pictures-only:checked~main .panels{grid-template-columns:minmax(0,1fr)}}
main{margin-block-start:1rem}
@media print{.view-choice,.view-choice+label{display:none}}
@media print{body{padding:0;background:white}main{display:block}section{break-inside:avoid;margin-bottom:1rem}img{max-height:46vh}}
"""
    return (f'<!doctype html><html lang="{lang}" dir="{direction}"><head><meta charset="utf-8">'
            f'<meta name="viewport" content="width=device-width, initial-scale=1"><title>{title}</title>'
            f'<style>:root{{--frame:{width}/{height}}}{style}</style></head>'
            f'<body><h1>{title}</h1><input class="view-choice" type="radio" name="board-view" id="pictures-only" aria-controls="storyboard" checked>'
            f'<label for="pictures-only">{pictures}</label><input class="view-choice" type="radio" name="board-view" id="directors-notes" aria-controls="storyboard">'
            f'<label for="directors-notes">{notes_view}</label><main id="storyboard">{"".join(sections)}</main><dialog aria-label="{viewer}">'
            f'<header><button id="close" type="button">{close}</button><button id="size" type="button">{size}</button><bdi class="annotation" id="caption"></bdi></header>'
            '<div class="enlarged"></div></dialog><script>'
            'const modal=document.querySelector("dialog"),frame=modal.querySelector(".enlarged");'
            'document.addEventListener("click",event=>{const btn=event.target.closest(".panel");if(!btn)return;'
            'frame.classList.remove("native");frame.replaceChildren(btn.querySelector("img").cloneNode(false));'
            'document.getElementById("caption").textContent=btn.parentElement.querySelector("figcaption").textContent;modal.showModal()});'
            'document.getElementById("close").onclick=()=>modal.close();document.getElementById("size").onclick=()=>frame.classList.toggle("native");'
            'modal.addEventListener("close",()=>frame.replaceChildren());</script></body></html>\n')


def write_html(output, document):
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=output.parent, delete=False) as handle:
            temporary = Path(handle.name)
            handle.write(document)
        os.replace(temporary, output)
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    output = args.output.resolve()
    if output.suffix.lower() not in {".htm", ".html"} or output == args.plan.resolve():
        parser.error("choose a separate HTML output file")
    write_html(output, compose(args.plan.resolve()))
    print(f"Storyboard ready: {output}")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError) as error:
        print(f"Storyboard error: {error}", file=sys.stderr)
        sys.exit(2)
