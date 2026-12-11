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
    plan = json.loads(plan_path.read_text(encoding="utf-8-sig"))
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
    shots = plan.get("shots")
    if not isinstance(shots, list) or not shots:
        raise ValueError("provide at least one shot")
    seen, cache, sections = set(), {}, []
    previous_start = -1
    for shot in shots:
        if not isinstance(shot, dict):
            raise ValueError("expected a shot object")
        shot_id = wording(shot, "shot_id")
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
            figures.append(f'<figure><img src="{image}" alt="{alt}"><figcaption>{label}</figcaption></figure>')
        time = f"{start:g}–{end:g} s"
        if lang.lower().split("-")[0] == "fa":
            time = f"{start:g} تا {end:g} ثانیه".translate(str.maketrans("0123456789.", "۰۱۲۳۴۵۶۷۸۹٫"))
        notes = [f'<p>{wording(shot, "action")}</p>']
        for field in ("sound_note", "join"):
            if shot.get(field):
                notes.append(f'<p>{wording(shot, field)}</p>')
        sections.append(f'<section><h2><code dir="ltr">{shot_id}</code> · <bdi>{time}</bdi></h2>'
                        f'<div class="panels">{"".join(figures)}</div>{"".join(notes)}</section>')
    width, height = aspect.split(":")
    style = """
*{box-sizing:border-box}body{max-width:76rem;margin:auto;padding:1.5rem;color:#242321;background:#faf9f6;font:17px/1.65 system-ui,Tahoma,sans-serif}
h1,h2{line-height:1.4}main{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,20rem),1fr));gap:1.2rem}
section{min-width:0;background:white;border:1px solid #ccc;padding:1rem}h2{font-size:1.1rem;margin:0 0 .7rem}
.panels{display:flex;flex-wrap:wrap;gap:.55rem}figure{flex:1 1 7rem;min-width:0;margin:0}
img{display:block;width:100%;aspect-ratio:var(--frame);object-fit:contain;background:#ebe9e6}
figcaption{font-size:.92rem;margin:.25rem 0}p{margin:.45rem 0}code,bdi{unicode-bidi:isolate}
@media print{body{padding:0;background:white}main{display:block}section{break-inside:avoid;margin-bottom:1rem}img{max-height:46vh}}
"""
    return (f'<!doctype html><html lang="{lang}" dir="{direction}"><head><meta charset="utf-8">'
            f'<meta name="viewport" content="width=device-width, initial-scale=1"><title>{title}</title>'
            f'<style>:root{{--frame:{width}/{height}}}{style}</style></head>'
            f'<body><h1>{title}</h1><main>{"".join(sections)}</main></body></html>\n')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    output = args.output.resolve()
    if output.suffix.lower() not in {".htm", ".html"} or output == args.plan.resolve():
        parser.error("choose a separate HTML output file")
    document = compose(args.plan.resolve())
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=output.parent, delete=False) as handle:
            temporary = Path(handle.name)
            handle.write(document)
        os.replace(temporary, output)
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)
    print(f"Storyboard ready: {output}")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError) as error:
        print(f"Storyboard error: {error}", file=sys.stderr)
        sys.exit(2)
