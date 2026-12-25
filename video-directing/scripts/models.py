"""Read the packaged model guides and check the mode the filmmaker actually confirmed."""
import argparse
from datetime import date
import json
from pathlib import Path
import re
import sys


PROFILES = Path(__file__).resolve().parents[1] / "references/video-models"


def profile(key):
    # Resolve by stem in the known local directory. Never fetch a profile or source URL.
    known = {p.stem: p for p in PROFILES.glob("*.md")}
    if not isinstance(key, str) or key not in known:
        raise ValueError("use a profile ID from models.py --list")
    doc = known[key].read_text(encoding="utf-8-sig")
    heading = doc.splitlines()[0].removeprefix("# ")
    meta = re.search(r"^(.+?) · (Documentation|Lifecycle) checked (\d{4}-\d\d-\d\d)", doc, re.M)
    sections = {title: body.strip() for title, body in
                re.findall(r"^## ([^\n]+)\n(.*?)(?=^## |\Z)", doc, re.M | re.S)}
    links = re.findall(r"\]\((https://[^)]+)\)", doc)
    if not meta or not links:
        raise ValueError(f"{key} needs a dated scope and source")
    archive = meta[2] == "Lifecycle"
    record = {"id": key, "title": heading, "scope": meta[1], "recovery_only": archive,
              "guide_date": date.fromisoformat(meta[3]).isoformat(), "sources": links,
              "file": "references/video-models/" + key + ".md"}
    if not archive:
        for field, title in [("decision", "Choose this route"), ("controls", "Inputs and controls")]:
            if not sections.get(title):
                raise ValueError(f"{key} needs {title}")
            record[field] = sections[title]
    record["steps"] = sections.get("Give the filmmaker these steps", "")
    if not record["steps"]:
        raise ValueError(f"{key} needs operator steps")
    return record


def profiles():
    for path in sorted(PROFILES.glob("*.md")):
        row = profile(path.stem)
        yield {key: row[key] for key in ("id", "title", "scope", "guide_date", "recovery_only")}


def mode_issue(tool):
    """Use one readiness rule for the review, operator card and execution gate."""
    binding = tool.get("binding")
    if binding and tool.get("mode_confirmation"):
        return "Use the packaged binding or a custom mode confirmation, not both."
    if binding:
        source = profile(binding["profile"])
        if source["recovery_only"]:
            return "Archived mode. Choose a current profile."
        if binding["checked_on"] < source["guide_date"]:
            return "Recheck mode settings against the newer guide."
    else:
        binding = tool.get("mode_confirmation")
        label = " " + re.sub(r"[^a-z0-9]+", " ", str(tool.get("label", "")).lower()) + " "
        for path in PROFILES.glob("*.md"):
            name = path.stem.removesuffix("-archive").replace("-", " ")
            if f" {name} " in label or name == "veo" and re.search(r" veo[0-9]", label):
                return f"Confirm the {path.stem} guide binding before generation."
        fields = ("interface", "version", "checked_on", "evidence")
        if not isinstance(binding, dict) or not all(isinstance(binding.get(k), str)
                                                   and binding[k].strip() for k in fields):
            return "Confirm the model version, interface and mode before generation."
    try:
        checked = date.fromisoformat(binding["checked_on"])
    except (ValueError, KeyError, TypeError):
        return "Invalid mode check date."
    if checked > date.today():
        return "Mode check date is in the future."
    return None


def check_binding(tool, shot, roles):
    """The local overview is a research pointer. Actual limits come from a verified mode."""
    # Record mode-specific exclusions with the selected host, without hard-coding
    # a vendor capability table that can go stale independently of the guides.
    pairs = tool.get("exclusive_roles", [])
    if not isinstance(pairs, list):
        raise ValueError("exclusive_roles must be a list of role pairs")
    for pair in pairs:
        if (not isinstance(pair, list) or len(pair) != 2 or
                not all(isinstance(role, str) and role in tool["slots"] for role in pair)
                or pair[0] == pair[1]):
            raise ValueError("declare a pair of different available slots in exclusive_roles")
        if all(role in roles for role in pair):
            raise ValueError("this mode cannot combine " + " and ".join(pair))
    if "binding" not in tool:
        return
    b = tool["binding"]
    fields = {"profile", "version", "interface", "checked_on", "method", "audio_mode", "prompt_format"}
    if not isinstance(b, dict) or set(b) != fields or not all(isinstance(v, str) and v.strip() for v in b.values()):
        raise ValueError("binding needs " + ", ".join(sorted(fields)))
    row = profile(b["profile"])
    if row["recovery_only"]:
        raise ValueError("recovery-only model. Choose a verified current model for a new shot")
    if not re.fullmatch(r"\d{4}-\d\d-\d\d", b["checked_on"]):
        raise ValueError("binding.checked_on needs YYYY-MM-DD")
    date.fromisoformat(b["checked_on"])
    if b["method"] != shot["method"] or b["audio_mode"] != shot.get("audio_mode"):
        raise ValueError("use a separately verified binding for this method and audio mode")
    if b["prompt_format"] not in ("plain", "timed") or bool(tool.get("timed_text")) != (b["prompt_format"] == "timed"):
        raise ValueError("match timed_text to the confirmed prompt format")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("id", nargs="?")
    parser.add_argument("--list", action="store_true", help="list model IDs with guide dates and archive status")
    args = parser.parse_args()
    if args.list == bool(args.id):
        parser.error("choose --list or one profile ID")
    print(json.dumps(list(profiles()) if args.list else profile(args.id), indent=2, ensure_ascii=False))


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    try:
        main()
    except (OSError, ValueError) as error:
        sys.exit(f"Model guide: {error}")
