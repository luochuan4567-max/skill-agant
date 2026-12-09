"""Synthetic, self-contained quick-start scene; execute only inside Blender."""
import argparse
import json
from pathlib import Path
import sys

import bpy
from mathutils import Vector


def box(name, position, dimensions, collection, color):
    bpy.ops.mesh.primitive_cube_add(size=1, location=position)
    obj = bpy.context.object
    obj.name = name
    obj.dimensions = dimensions
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    obj.color = (*color, 1)
    for parent in list(obj.users_collection):
        parent.objects.unlink(obj)
    collection.objects.link(obj)
    return obj


def inspect():
    scene = bpy.context.scene
    camera = scene.camera
    if (scene.frame_start, scene.frame_end, scene.render.fps, scene.render.fps_base) != (1, 300, 30, 1):
        raise RuntimeError("Expected 300 frames at 30 fps.")
    if (scene.render.resolution_x, scene.render.resolution_y) != (1280, 720):
        raise RuntimeError("Expected 16:9 render.")
    if not camera or camera.animation_data is None:
        raise RuntimeError("No animated active camera.")
    samples = []
    initial = scene.frame_current
    for frame in (1, 150, 300):
        scene.frame_set(frame)
        samples.append({"frame": frame, "position": list(camera.matrix_world.translation),
                        "lens_mm": camera.data.lens})
    scene.frame_set(initial)
    if not all(Vector(a["position"]) != Vector(b["position"]) for a, b in zip(samples, samples[1:])):
        raise RuntimeError("Camera position did not change.")
    names = ["CITY", "CLOUD_BLOCKOUT", "FIGURE", "AVATAR", "CAMERA"]
    if not all(scene.collection.children.get(name) for name in names):
        raise RuntimeError("Required staging collections not found.")
    return {"ok": True, "width": 1280, "height": 720, "frames": 300, "fps": 30,
            "seconds": 10, "collections": names, "camera": samples}


def generate(out, stills):
    scene = bpy.context.scene
    for obj in list(scene.objects):
        bpy.data.objects.remove(obj, do_unlink=True)
    # A fresh, isolated Blender process is used. No existing file is passed here.
    groups = {}
    for key in ("CITY", "CLOUD_BLOCKOUT", "FIGURE", "AVATAR", "CAMERA"):
        col = bpy.data.collections.new(key)
        scene.collection.children.link(col)
        groups[key] = col
    scene.unit_settings.system = "METRIC"
    scene.unit_settings.scale_length = 1.0
    box("SM_CityFloor", (0, 0, -.35), (44, 38, .7), groups["CITY"], (.30, .32, .36))
    for i in range(-5, 6):
        box(f"SM_CityWall_{i+6:02}", (i * 3.5, 1, 1.5),
            (3.1, 1.4, 3.2 + (i % 2)), groups["CITY"], (.55, .55, .55))
    box("SM_Figure", (0, 5, 7), (1, 1, 2), groups["FIGURE"], (.76, .57, .42))
    box("SM_Avatar", (0, 15, 16), (8, 3, 23), groups["AVATAR"], (.77, .79, .83))
    box("SM_CloudProxy", (0, 9, 4.5), (31, 2.5, 1.1),
        groups["CLOUD_BLOCKOUT"], (.45, .52, .65))
    data = bpy.data.cameras.new("Camera_Previs")
    cam = bpy.data.objects.new("CAM_Previs", data)
    groups["CAMERA"].objects.link(cam)
    scene.camera = cam
    data.lens = 32
    for frame, xyz, target in [
        (1, (7, -25, 2.5), (0, 10, 9)),
        (150, (1, -21, 5.5), (0, 12, 12)),
        (300, (-3, -31, 10), (0, 13, 14)),
    ]:
        cam.location = xyz
        cam.rotation_euler = (Vector(target) - Vector(xyz)).to_track_quat("-Z", "Y").to_euler()
        cam.keyframe_insert(data_path="location", frame=frame)
        cam.keyframe_insert(data_path="rotation_euler", frame=frame)
    scene.frame_start = 1
    scene.frame_end = 300
    scene.render.fps = 30
    scene.render.fps_base = 1
    scene.render.resolution_x, scene.render.resolution_y = 1280, 720
    scene.render.resolution_percentage = 100
    scene.render.engine = "BLENDER_WORKBENCH"
    scene.display.shading.color_type = "OBJECT"
    scene.render.image_settings.file_format = "PNG"
    scene.frame_set(1)
    info = inspect()
    bpy.ops.wm.save_as_mainfile(filepath=str(out / "shot-smoke.blend"))
    if stills:
        for frame in (1, 150, 300):
            scene.frame_set(frame)
            scene.render.filepath = str(out / f"frame-{frame:03}.png")
            bpy.ops.render.render(write_still=True)
    return info


def main():
    ap = argparse.ArgumentParser()
    mode = ap.add_mutually_exclusive_group(required=True)
    mode.add_argument("--out", type=Path)
    mode.add_argument("--inspect", action="store_true")
    ap.add_argument("--stills", action="store_true")
    args = ap.parse_args(sys.argv[sys.argv.index("--") + 1:])
    result = inspect() if args.inspect else generate(args.out, args.stills)
    print("@@JSON@@" + json.dumps(result))


if __name__ == "__main__":
    main()
