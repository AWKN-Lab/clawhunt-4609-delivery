"""Render city_pulse frames (ClawHunt #4609) — per-shot subdirectories, PNG 16-bit.

Usage:
  blender -b 01_project/city_pulse.blend -P 01_project/render_shots.py -- \
      --out <OUT_DIR> --res 960 540 --samples 4 --start 1 --end 960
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
ap.add_argument("--res", type=int, nargs=2, default=[960, 540])
ap.add_argument("--samples", type=int, default=4)
ap.add_argument("--start", type=int, default=1)
ap.add_argument("--end", type=int, default=960)
ap.add_argument("--shotlen", type=int, default=160)
ap.add_argument("--force", type=int, default=0)
args = ap.parse_args(argv)

scene = bpy.context.scene
scene.render.engine = "CYCLES"
scene.cycles.device = "CPU"
scene.cycles.samples = args.samples
scene.cycles.use_adaptive_sampling = True
scene.cycles.adaptive_threshold = 0.05
scene.cycles.sample_clamp_indirect = 10
scene.cycles.use_denoising = True
try:
    scene.cycles.denoising_prefilter = "FAST"
except TypeError:
    pass
scene.render.resolution_x, scene.render.resolution_y = args.res
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = "PNG"
scene.render.image_settings.color_mode = "RGBA"
scene.render.image_settings.color_depth = "16"
scene.render.use_persistent_data = True

log = []
for fr in range(args.start, args.end + 1):
    shot = (fr - 1) // args.shotlen + 1
    d = os.path.join(args.out, "04_render", "shot%02d" % shot)
    os.makedirs(d, exist_ok=True)
    path = os.path.join(d, "frame_%04d.png" % fr)
    if os.path.exists(path) and os.path.getsize(path) > 0 and not args.force:
        print("###SKIP### %s exists" % path, flush=True)
        continue
    scene.frame_set(fr)
    scene.render.filepath = path
    t0 = time.time()
    bpy.ops.render.render(write_still=True)
    dt = time.time() - t0
    log.append({"frame": fr, "shot": shot, "seconds": round(dt, 2), "path": path})
    print("###FRAME### " + json.dumps(log[-1]), flush=True)

print("###RENDER_DONE### frames=%d total_seconds=%.1f mean=%.2f" % (
    len(log), sum(x["seconds"] for x in log),
    (sum(x["seconds"] for x in log) / len(log)) if log else 0.0), flush=True)
