"""Blender background rehearsal from data-only keyed primitives. See production-gates.md."""
import argparse
import json
import math
from pathlib import Path
import sys


def parse_track(keys, width, count):
    """Frame indices start at zero in this clip. Each row is [frame, *values]."""
    previous = -1
    if not isinstance(keys, list) or not keys:
        raise ValueError("supply keyed poses")
    for row in keys:
        if (not isinstance(row, list) or len(row) != width + 1 or type(row[0]) is not int
                or not previous < row[0] < count or any(type(v) not in (int, float)
                or not math.isfinite(v) for v in row[1:])):
            raise ValueError(f"expected ascending frames with {width} finite values")
        previous = row[0]
    if keys[0][0] != 0:
        raise ValueError("include the opening pose at frame zero")
    index = 0
    for frame in range(count):
        while index + 1 < len(keys) and keys[index + 1][0] <= frame:
            index += 1
        left = keys[index]
        right = keys[min(index + 1, len(keys) - 1)]
        t = 0 if right is left else (frame - left[0]) / (right[0] - left[0])
        yield frame + 1, [a + (b-a)*t for a, b in zip(left[1:], right[1:])]


def prepare(path, sid):
    from production import verified_plan
    from workflow import check
    plan, shots, _ = verified_plan(path, sid=sid)
    check(plan, shots, path.resolve().parent, "preview", sid)
    shot = next(s for s in shots if s["shot_id"] == sid)
    data = shot["blockout"]
    fps = plan["delivery"]["fps"]
    seconds = shot.get("generation_duration_s") or (shot["edit_range_s"][1]-shot["edit_range_s"][0])
    count = round(seconds * fps)
    if type(fps) is not int or fps > 240 or not count or abs(count-seconds*fps) > 1e-6:
        raise ValueError("use an integer preview rate and exact frame boundaries")
    aspect = list(map(int, plan["delivery"]["aspect_ratio"].split(":")))
    scale = data["scale"]
    if type(scale) is not int or not 1 <= scale or max(aspect) * scale > 1920:
        raise ValueError("choose a positive preview scale with the long side at most 1920")
    return data, [n*scale for n in aspect], fps, count


def render(data, size, fps, count, out):
    import bpy
    from mathutils import Vector
    if not bpy.app.background or bpy.data.filepath:
        raise ValueError("run in a new factory background process only")
    if out.exists():
        raise FileExistsError("choose a new preview folder")
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.name = "Motion rehearsal only"
    scene["asset_role"] = "motion"
    scene.render.engine = "BLENDER_WORKBENCH"
    scene.display.shading.color_type = "OBJECT"
    scene.display.shading.light = "STUDIO"
    scene.display.shading.show_shadows = True
    scene.display.shading.show_cavity = True
    scene.display.render_aa = "FXAA"
    scene.render.resolution_x, scene.render.resolution_y = size
    scene.render.resolution_percentage = 100
    scene.render.fps = fps
    scene.frame_start, scene.frame_end = 1, count
    scene.render.image_settings.file_format = "PNG"
    scene.render.filepath = str(out / "proof-")
    bpy.ops.object.camera_add()
    camera = bpy.context.object
    scene.camera = camera
    camera.data.lens = float(data["lens_mm"])
    if camera.data.lens <= 0 or not math.isfinite(camera.data.lens):
        raise ValueError("invalid lens")
    camera.rotation_mode = "QUATERNION"

    def orient(obj, vector, axis, frame):
        if vector.length < 1e-6:
            raise ValueError(f"zero direction on {obj.name} at {frame}")
        q = vector.to_track_quat(axis, "Y")
        if frame > 1 and obj.rotation_quaternion.dot(q) < 0:
            q.negate()
        obj.rotation_quaternion = q
        obj.keyframe_insert("rotation_quaternion", frame=frame)

    for frame, values in parse_track(data["camera"], 6, count):
        camera.location = Vector(values[:3])
        camera.keyframe_insert("location", frame=frame)
        orient(camera, Vector(values[3:]) - camera.location, "-Z", frame)
    for name, spec in data["parts"].items():
        shape = spec["shape"]
        if shape == "box":
            bpy.ops.mesh.primitive_cube_add()
        elif shape == "oval":
            bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=10)
        elif shape == "rod":
            bpy.ops.mesh.primitive_cylinder_add(vertices=10)
        else:
            raise ValueError(f"{name}: choose box, oval or rod")
        obj = bpy.context.object
        obj.name = name
        obj.color = (*spec["color"], 1)
        obj.rotation_mode = "QUATERNION"
        if shape != "rod":
            obj.scale = Vector(spec["size"]) * .5
        keys = spec["keys"]
        for frame, values in parse_track(keys, 6 if shape == "rod" else 3, count):
            a = Vector(values[:3])
            if shape == "rod":
                b = Vector(values[3:])
                orient(obj, b-a, "Z", frame)
                obj.scale = (spec["radius"], spec["radius"], (b-a).length * .5)
                obj.keyframe_insert("scale", frame=frame)
                obj.location = (a+b)*.5
            else:
                obj.location = a
            obj.keyframe_insert("location", frame=frame)
            if len(keys) == 1:
                break
    scene.frame_set(1)
    out.mkdir()
    bpy.ops.wm.save_as_mainfile(filepath=str(out / "motion.blend"))
    bpy.ops.render.render(animation=True)
    if len(list(out.glob("proof-*.png"))) != count:
        raise RuntimeError("partial render. Review the error before retrying")
    print(json.dumps({"role": "motion", "frames": count, "size": size, "fps": fps}))


if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", type=Path)
    parser.add_argument("shot")
    parser.add_argument("out", type=Path)
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:])
    render(*prepare(args.plan, args.shot), args.out.resolve())
