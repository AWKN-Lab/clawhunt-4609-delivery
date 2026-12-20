"""Regenerate manifest.json (file inventory + sha256) for the #4609 delivery tree.

Run from the delivery root:
  python3 01_project/make_manifest.py --root <DELIVERY_ROOT> --out manifest.json
"""
import argparse
import hashlib
import json
import os

ap = argparse.ArgumentParser()
ap.add_argument("--root", required=True)
ap.add_argument("--out", default="manifest.json")
args = ap.parse_args()

ROOT = os.path.abspath(args.root)
SKIP_DIRS = {".git"}


def sha256_of(path, chunk=1024 * 1024):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        while True:
            b = fh.read(chunk)
            if not b:
                break
            h.update(b)
    return h.hexdigest()


files = []
for dirpath, dirnames, filenames in os.walk(ROOT):
    dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
    for fn in sorted(filenames):
        p = os.path.join(dirpath, fn)
        rel = os.path.relpath(p, ROOT)
        if rel == args.out:
            continue
        if rel.replace(os.sep, "/") == "01_project/SOLUTION_4609.md":
            continue  # the delivery body itself is not part of the package inventory
        files.append({
            "path": rel.replace(os.sep, "/"),
            "bytes": os.path.getsize(p),
            "sha256": sha256_of(p),
        })

manifest = {
    "order_id": 4609,
    "project": "夜城脉动 city_pulse",
    "generator": "01_project/make_manifest.py",
    "file_count": len(files),
    "total_bytes": sum(f["bytes"] for f in files),
    "files": files,
}
with open(os.path.join(ROOT, args.out), "w", encoding="utf-8") as fh:
    json.dump(manifest, fh, ensure_ascii=False, indent=1)
print("###MANIFEST### files=%d bytes=%d" % (manifest["file_count"], manifest["total_bytes"]))
