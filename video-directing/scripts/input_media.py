"""Inspect only local inputs to the requested render. Drafts remain portable."""
from fractions import Fraction
import json
import math
from pathlib import Path
import subprocess


def measure(path):
    if str(path).startswith(("//", "\\\\")) or not path.is_file():
        raise ValueError("use a regular local file")
    formats = ("mov,matroska,webm,avi,wav,mp3,flac,ogg,aac,image2,png_pipe,jpeg_pipe,"
               "webp_pipe,bmp_pipe,tiff_pipe,exr_pipe")
    try:
        job = subprocess.run(["ffprobe", "-v", "error", "-protocol_whitelist", "file",
                              "-format_whitelist", formats, "-show_streams", "-show_format",
                              "-of", "json", str(path)], capture_output=True, timeout=60)
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise ValueError("FFprobe unavailable or timed out. Check the local input before execution") from exc
    if job.returncode:
        raise ValueError(f"{path.name}: unable to verify media type. Check format and decode")
    info = json.loads(job.stdout)
    streams = info.get("streams", [])
    video = next((s for s in streams if s["codec_type"] == "video"
                  and not s.get("disposition", {}).get("attached_pic")), None)
    audio = next((s for s in streams if s["codec_type"] == "audio"), None)
    fmt = info["format"]
    image = fmt["format_name"].endswith("_pipe") or fmt["format_name"] == "image2"
    return video, audio, image, fmt


def check_inputs(plan, shot, root, cache):
    for res in shot["resources"]:
        role = res["role"]
        target = res.get("asset_role") == "target" and shot.get("transfer") and role == "check"
        if role in {"board", "post"} or (role == "check" and not target):
            continue
        if not res.get("file"):
            raise ValueError(f"{res['asset']}: supply this input first")
        path = (root / res["file"]).resolve()
        if not path.is_relative_to(root.resolve()):
            raise ValueError("use project media")
        if ("probe", path) not in cache:
            cache["probe", path] = measure(path)
        v, audio, image, fmt = cache["probe", path]
        if role == "audio_reference":
            if not audio:
                raise ValueError(f"{path.name}: expected an audio stream")
            continue
        if not v:
            raise ValueError(f"{path.name}: missing visual stream")
        if target or role in {"first_frame", "last_frame", "image_reference", "keyframe"}:
            if not image:
                raise ValueError(f"{path.name}: use a single image in {role}")
        if role in {"video_input", "video_reference"} and image:
            raise ValueError(f"{path.name}: expected a video in {role}")
        aligned = res.get("asset_role") in {"motion", "control"} or target
        if aligned:
            x, y = map(int, plan["delivery"]["aspect_ratio"].split(":"))
            if (not math.isclose(v["width"] / v["height"], x / y, rel_tol=.005)
                    or v.get("sample_aspect_ratio") not in (None, "1:1", "N/A")
                    or any(s.get("rotation") for s in v.get("side_data_list", []))):
                raise ValueError(f"{path.name}: check transfer framing, rotation and crop")
        if not image and (aligned or role in {"video_input", "video_reference"}):
            duration = float(v.get("duration") or fmt.get("duration") or 0)
            rate = v.get("avg_frame_rate", "0/0")
            fps = 0 if rate == "0/0" else float(Fraction(rate))
            if not (duration > 0 and math.isfinite(duration) and fps > 0):
                raise ValueError(f"{path.name}: measure video duration and frame rate")
            required = shot["generation_duration_s"] if aligned else res.get("duration_s")
            if required and abs(duration - required) > max(.001, .5 / fps):
                raise ValueError(f"{path.name}: measured duration {duration:g}s, expected {required:g}s")
            if aligned and (abs(float(v.get("start_time", 0))) > .001 or not plan["delivery"].get("fps")):
                raise ValueError(f"{path.name}: align the start and confirm delivery fps")
            for expected in [res.get("fps"), plan["delivery"].get("fps") if aligned else None]:
                if expected and abs(expected - fps) > .001:
                    raise ValueError(f"{path.name}: measured {fps:g} fps, expected {expected:g}. Conform and review")
            if aligned and v.get("nb_frames") and int(v["nb_frames"]) != round(required * fps):
                raise ValueError(f"{path.name}: mismatched transfer frame count")
