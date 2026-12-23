"""Export the checked handoff and its explicit local dependencies into a new ZIP."""
import json
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

from production_page import render


def pack(destination, source, plan, shots, board):
    root = source.parent
    if destination.suffix.lower() != ".zip" or destination.exists():
        raise ValueError("choose a new ZIP path for the portable project")
    used = {item["asset"] for shot in shots for item in shot["resources"]}
    used.update(shot["take"] for shot in shots if shot.get("take"))
    groups = {s.get("transfer", {}).get("pilot_group") or s.get("pilot_group") for s in shots}
    used.update(p["asset"] for group, p in plan.get("workflow", {}).get("pilots", {}).items()
                if group in groups and p.get("asset"))
    assets = {k: v for k, v in plan.get("assets", {}).items() if k in used}
    files = {}

    def add(folder, name):
        path = folder / name
        if ".." in Path(name).parts or "\\" in name or ":" in name or not path.resolve().is_relative_to(root):
            raise ValueError(f"use portable project-relative paths with forward slashes: {name}")
        relative = path.relative_to(root).as_posix()
        if path.resolve() != path or relative.casefold() in {"production.html", "production.json"}:
            raise ValueError(f"rename conflicting or linked bundle file: {name}")
        files[relative] = path

    for asset in assets.values():
        if "file" in asset:
            add(root, asset["file"])
    if plan.get("storyboard_file"):
        add(root, plan["storyboard_file"])
    if board:
        add(root, plan["storyboard_plan"])
        for shot in json.loads(board.read_text(encoding="utf-8-sig"))["shots"]:
            for panel in shot["panels"]:
                add(board.parent, panel["file"])
    if len(set(name.casefold() for name in files)) != len(files):
        raise ValueError("case-insensitive filename collision in portable project")
    portable = dict(plan, assets=assets)
    html = render(portable, shots, root, root, "production.json")
    with ZipFile(destination, "x", compression=ZIP_DEFLATED) as archive:
        archive.writestr("production.json", json.dumps(portable, ensure_ascii=False, indent=2))
        archive.writestr("production.html", html)
        for name, file in sorted(files.items()):
            archive.write(file, name)
