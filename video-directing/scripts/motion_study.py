"""Measure an authored Blender rehearsal before treating it as movement evidence."""
import argparse
import json
import math
from pathlib import Path
import sys

from blockout import parse_track, prepare
from workflow import digest


def measure(block, count):
    """Use authored units and zero-based inclusive contact windows."""
    parts = block["parts"]
    issues, rods, contacts = [], {}, []
    rules = block.get("motion_checks", {})
    allowed = rules.get("rigid_tolerance", .03)
    if type(allowed) not in (int, float) or not math.isfinite(allowed) or allowed < 0:
        raise ValueError("use a non-negative fractional length tolerance")
    rigid = rules.get("rigid", [])
    if not isinstance(rigid, list) or set(rigid) - parts.keys():
        raise ValueError("identify each rigid rod in the blockout")
    for name, part in parts.items():
        if part["shape"] != "rod":
            if name in rigid:
                raise ValueError(f"{name}: only rods have two measured ends")
            continue
        lengths = [math.dist(row[:3], row[3:]) for _, row in parse_track(part["keys"], 6, count)]
        shortest, longest = min(lengths), max(lengths)
        if shortest <= 0:
            raise ValueError(f"{name}: coincident ends")
        ratio = longest / shortest
        rods[name] = {"min": shortest, "max": longest, "ratio": ratio,
                      "declared_rigid": name in rigid, "check_length": ratio > 1 + allowed}
        if name in rigid and ratio > 1 + allowed:
            issues.append(f"{name}: rigid segment length changed by {(ratio - 1)*100:.1f}%")
    for rule in rules.get("contacts", []):
        name, (a, b), limit = rule["part"], rule["frames"], rule["max_drift"]
        if (type(a) is not int or type(b) is not int or not 0 <= a < b < count or
                type(limit) not in (int, float) or not math.isfinite(limit) or limit < 0):
            raise ValueError("check contact frames and permitted travel in world units")
        part = parts[name]
        rod = part["shape"] == "rod"
        end = rule.get("point", "end" if rod else "center")
        if end not in (("start", "end") if rod else ("center",)):
            raise ValueError(f"{name}: choose the support point explicitly")
        positions = [pos[-3:] if end == "end" else pos[:3]
                     for f, pos in parse_track(part["keys"], 6 if rod else 3, count) if a <= f - 1 <= b]
        drift = max(math.dist(positions[0], xy) for xy in positions)
        contacts.append({"part": name, "frames": [a, b], "drift": drift, "limit": limit})
        if drift > limit:
            issues.append(f"{name}: support drift {drift:.4g} in frames {a}–{b}")
    return {"motion_key": digest(block), "rods": rods, "contacts": contacts, "issues": issues,
            "status": "revise" if issues else "inspect playback",
            "next": "Inspect silhouettes, weight, contacts and the exit on screen. Obtain a motion verdict.",
            "transfer_approved": False}


if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", type=Path)
    parser.add_argument("shot")
    args = parser.parse_args()
    try:
        block, size, fps, count = prepare(args.plan, args.shot)
        result = measure(block, count)
        print(json.dumps(dict(result, size=size, fps=fps, frames=count), indent=2))
        sys.exit(2 if result["issues"] else 0)
    except (ValueError, KeyError, TypeError, OSError) as exc:
        sys.exit(f"Motion review: {exc}")
