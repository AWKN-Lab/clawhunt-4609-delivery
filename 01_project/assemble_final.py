"""Assemble 07_output/ final film + 08_preview/ contact sheets (ClawHunt #4609).

Usage:
  python3 01_project/assemble_final.py --root <DELIVERY_ROOT>
Needs a complete 04_render/shot01..shot06/frame_XXXX.png set (960 frames).
"""
import argparse
import glob
import hashlib
import json
import os
import subprocess

ap = argparse.ArgumentParser()
ap.add_argument("--root", required=True)
args = ap.parse_args(argv)
ROOT = os.path.abspath(args.root)
RENDER = os.path.join(ROOT, "04_render")
OUTDIR = os.path.join(ROOT, "07_output")
PREVIEW = os.path.join(ROOT, "08_preview")
os.makedirs(OUTDIR, exist_ok=True)
os.makedirs(PREVIEW, exist_ok=True)

shots = []
for si in range(1, 7):
    files = sorted(glob.glob(os.path.join(RENDER, "shot%02d" % si, "frame_*.png")))
    shots.append(files)
missing = [(i + 1, 960 - len(f)) for i, f in enumerate(shots) if len(f) != 160]
if missing:
    print("###ASSEMBLE### INCOMPLETE missing=%s" % missing)
    raise SystemExit(2)

# ---- concat list (one entry per frame, in timeline order)
concat = os.path.join(ROOT, "01_project", "concat_4609.txt")
with open(concat, "w", encoding="utf-8") as fh:
    for files in shots:
        for f in files:
            fh.write("file '%s'\n" % f.replace("'", "'\\''"))

mp4 = os.path.join(OUTDIR, "city_pulse_40s_960x540_24fps.mp4")
cmd = ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-f", "concat", "-safe", "0",
       "-i", concat, "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "16",
       "-r", "24", "-movflags", "+faststart", mp4]
subprocess.run(cmd, check=True)
print("###ASSEMBLE### mp4=%s bytes=%d" % (mp4, os.path.getsize(mp4)))

# ---- contact sheets: first / middle / last frame of every shot
from PIL import Image, ImageDraw
rows = []
for si, files in enumerate(shots, start=1):
    picks = [files[0], files[len(files) // 2], files[-1]]
    row = [Image.open(p).convert("RGB").resize((320, 180)) for p in picks]
    rows.append((si, row))
w, h = 320 * 3 + 40, 180 * len(rows) + 20
sheet = Image.new("RGB", (w, h), (18, 18, 20))
d = ImageDraw.Draw(sheet)
for r, (si, row) in enumerate(rows):
    for c, im in enumerate(row):
        sheet.paste(im, (10 + c * 320, 10 + r * 180))
    d.text((10, 12 + r * 180), "", fill=(230, 230, 230))
sheet_path = os.path.join(PREVIEW, "contact_sheet_6shots_first_mid_last.png")
sheet.save(sheet_path)
print("###ASSEMBLE### contact_sheet=%s" % sheet_path)

# ---- per-shot low-bitrate previews (one mp4 per shot)
for si, files in enumerate(shots, start=1):
    lst = os.path.join(ROOT, "01_project", "concat_shot%02d.txt" % si)
    with open(lst, "w", encoding="utf-8") as fh:
        for f in files:
            fh.write("file '%s'\n" % f.replace("'", "'\\''"))
    out = os.path.join(PREVIEW, "shot%02d_preview.mp4" % si)
    subprocess.run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-f", "concat",
                    "-safe", "0", "-i", lst, "-c:v", "libx264", "-pix_fmt", "yuv420p",
                    "-crf", "28", "-r", "24", out], check=True)
    print("###ASSEMBLE### shot_preview=%s" % out)

# ---- hash of the film
h = hashlib.sha256()
with open(mp4, "rb") as fh:
    for chunk in iter(lambda: fh.read(1 << 20), b""):
        h.update(chunk)
print("###ASSEMBLE### mp4_sha256=%s" % h.hexdigest())
print("###ASSEMBLE### DONE")
