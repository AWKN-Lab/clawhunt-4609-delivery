"""Build 05_edit/city_pulse_edit.blend — the 40-second VSE editing project (ClawHunt #4609).

One image strip (960 frames, 24 fps) fed from 04_render/shotNN/frame_XXXX.png.
Paths are relative to the .blend (//../04_render/...), so the folder stays portable.

Run:
  blender -b -P 05_edit/build_edit_project.py -- --root <DELIVERY_ROOT>
"""
import argparse
import os
import sys

import bpy

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument("--root", required=True)
args = ap.parse_args(argv)

ROOT = os.path.abspath(args.root)
RENDER = os.path.join(ROOT, "04_render")
OUT = os.path.join(ROOT, "05_edit", "city_pulse_edit.blend")

frames = []
for shot in range(1, 7):
    d = os.path.join(RENDER, "shot%02d" % shot)
    for fr in range(1 + (shot - 1) * 160, 1 + shot * 160):
        p = os.path.join(d, "frame_%04d.png" % fr)
        if os.path.exists(p):
            frames.append((fr, p))

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in     [i.identifier for i in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items] else "BLENDER_EEVEE"
sc.render.fps = 24
sc.frame_start = 1
sc.frame_end = 960
sc.render.resolution_x = 960
sc.render.resolution_y = 540
sc.render.resolution_percentage = 100
sc.render.image_settings.file_format = "PNG"
sc.render.image_settings.color_mode = "RGB"

if not frames:
    raise SystemExit("no rendered frames found under %s" % RENDER)

strip = sc.sequence_editor_create()
seq = strip.sequences.new_image(name="city_pulse_40s", filepath=frames[0][1],
                                channel=1, frame_start=1)
for fr, p in frames[1:]:
    seq.elements.append(os.path.basename(p))
seq.frame_final_duration = len(frames)
try:
    seq.colorspace_settings.name = "sRGB"
except Exception:
    pass

os.makedirs(os.path.dirname(OUT), exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print("###EDIT### frames=%d strip_duration=%d out=%s" % (len(frames), seq.frame_final_duration, OUT))
