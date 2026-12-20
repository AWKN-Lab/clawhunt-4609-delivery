"""Assemble 07_output/ final film + per-shot zips + 08_preview/ contact sheets (ClawHunt #4609).

Usage:
  python3 01_project/assemble_final.py --root <DELIVERY_ROOT>
Requires a complete 04_render/shot01..shot06/frame_XXXX.png set (960 frames).
"""
import glob
import hashlib
import os
import subprocess
import sys
import zipfile

ROOT = os.path.abspath(sys.argv[sys.argv.index("--root") + 1]) if "--root" in sys.argv else os.path.abspath(".")
RENDER = os.path.join(ROOT, "04_render")
OUTDIR = os.path.join(ROOT, "07_output")
PREVIEW = os.path.join(ROOT, "08_preview")
FLAT = os.path.join(OUTDIR, "_frames_all")
os.makedirs(OUTDIR, exist_ok=True)
os.makedirs(PREVIEW, exist_ok=True)
os.makedirs(FLAT, exist_ok=True)

shots = []
for si in range(1, 7):
    files = sorted(glob.glob(os.path.join(RENDER, "shot%02d" % si, "frame_*.png")))
    shots.append(files)
missing = [(i + 1, 160 - len(f)) for i, f in enumerate(shots) if len(f) != 160]
if missing:
    print("###ASSEMBLE### INCOMPLETE missing=%s" % missing)
    raise SystemExit(2)

# ---- flat symlink view for the image2 demuxer (frame_0001 .. frame_0960)
for si, files in enumerate(shots, start=1):
    for f in files:
        dst = os.path.join(FLAT, os.path.basename(f))
        if not os.path.exists(dst):
            os.symlink(f, dst)


def run(cmd):
    subprocess.run(cmd, check=True)


# ---- final film (960 frames, 24 fps)
mp4 = os.path.join(OUTDIR, "city_pulse_40s_960x540_24fps.mp4")
run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-framerate", "24",
     "-i", os.path.join(FLAT, "frame_%04d.png"),
     "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "16", "-r", "24",
     "-movflags", "+faststart", mp4])
print("###ASSEMBLE### mp4=%s bytes=%d" % (mp4, os.path.getsize(mp4)))

# ---- per-shot previews
for si in range(1, 7):
    out = os.path.join(PREVIEW, "shot%02d_preview.mp4" % si)
    run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-framerate", "24",
         "-i", os.path.join(RENDER, "shot%02d" % si, "frame_%04d.png" % ((si - 1) * 160 + 1)),
         "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "28", "-r", "24", out])
    print("###ASSEMBLE### shot_preview=%s" % out)

# ---- contact sheet: first / middle / last of every shot
from PIL import Image, ImageDraw

rows = []
for si, files in enumerate(shots, start=1):
    picks = [files[0], files[len(files) // 2], files[-1]]
    rows.append((si, [Image.open(p).convert("RGB").resize((320, 180)) for p in picks]))
sheet = Image.new("RGB", (320 * 3 + 20, 180 * len(rows) + 20), (16, 16, 18))
d = ImageDraw.Draw(sheet)
for r, (si, imgs) in enumerate(rows):
    for c, im in enumerate(imgs):
        sheet.paste(im, (10 + c * 320, 10 + r * 180))
    d.text((12, 12 + r * 180 + 2), "shot%02d" % si, fill=(240, 220, 160))
sheet_path = os.path.join(PREVIEW, "contact_sheet_6shots_first_mid_last.png")
sheet.save(sheet_path)
print("###ASSEMBLE### contact_sheet=%s" % sheet_path)

# ---- per-shot zips of the 16-bit frame sequence (skip with SKIP_ZIPS=1)
for si, files in enumerate([] if os.environ.get("SKIP_ZIPS") == "1" else shots, start=1):
    zp = os.path.join(OUTDIR, "shot%02d_frames.zip" % si)
    with zipfile.ZipFile(zp, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=1) as zf:
        for f in files:
            zf.write(f, "shot%02d/%s" % (si, os.path.basename(f)))
    print("###ASSEMBLE### shot_zip=%s bytes=%d" % (zp, os.path.getsize(zp)))


def sha256_of(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


print("###ASSEMBLE### mp4_sha256=%s" % sha256_of(mp4))
for si in range(1, 7):
    zp = os.path.join(OUTDIR, "shot%02d_frames.zip" % si)
    print("###ASSEMBLE### shot%02d_zip_sha256=%s" % (si, sha256_of(zp)))
print("###ASSEMBLE### DONE")
