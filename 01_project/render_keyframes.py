"""Render the 18 full-quality reference frames (1280x720 / 8 samples) for #4609.

One frame per shot boundary (first / middle / last) at the bid-promised quality
settings, written to 08_preview/keyframes_1280x720/ for side-by-side comparison
with the delivered 960x540 frames of the same frame number.

Usage:
  blender -b 01_project/city_pulse.blend -P 01_project/render_keyframes.py -- \\
      --out <DELIVERY_ROOT>
"""
import argparse
import json
import os
import sys
import time

import bpy

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument("--out", required=True)
args = ap.parse_args(argv)

OUT = os.path.abspath(args.out)
DEST = os.path.join(OUT, "08_preview", "keyframes_1280x720")
os.makedirs(DEST, exist_ok=True)

scene = bpy.context.scene
scene.render.engine = "CYCLES"
scene.cycles.device = "CPU"
scene.cycles.samples = 8
scene.cycles.use_adaptive_sampling = True
scene.cycles.adaptive_threshold = 0.05
scene.cycles.sample_clamp_indirect = 10
scene.cycles.use_denoising = True
try:
    scene.cycles.denoising_prefilter = "ACCURATE"
except TypeError:
    pass
scene.render.resolution_x, scene.render.resolution_y = 1280, 720
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = "PNG"
scene.render.image_settings.color_mode = "RGBA"
scene.render.image_settings.color_depth = "16"

targets = []
for si in range(1, 7):
    first = 1 + (si - 1) * 160
    for label, fr in (("first", first), ("mid", first + 79), ("last", first + 159)):
        targets.append((si, label, fr))

for si, label, fr in targets:
    path = os.path.join(DEST, "shot%02d_%s_frame_%04d.png" % (si, label, fr))
    if os.path.exists(path) and os.path.getsize(path) > 0:
        print("###KEYSKIP### %s" % path, flush=True)
        continue
    scene.frame_set(fr)
    scene.render.filepath = path
    t0 = time.time()
    bpy.ops.render.render(write_still=True)
    print("###KEY### %s seconds=%.1f" % (json.dumps({"shot": si, "label": label, "frame": fr, "path": path}), time.time() - t0), flush=True)

print("###KEYDONE### count=%d" % len(targets), flush=True)
