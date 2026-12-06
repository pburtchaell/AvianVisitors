#!/usr/bin/env python3
"""Move the Colorado Front Range birds out of esp32-seeed/images/ and into
avian/assets/illustrations/, with the other illustrations, then rebuild the
dims and masks tables.

Run from the repo root, on a Pi 4B or a Mac mini, not a Pi 3A+:
    python3 esp32-seeed/tools/move-front-range-birds.py
    python3 esp32-seeed/tools/move-front-range-birds.py --delete-source

Without --delete-source this only copies and verifies. With it, after the
copies verify by md5, it removes esp32-seeed/images/cutouts/ and
esp32-seeed/images/generated/ . Commit the result as one change: the 16
illustrations added, dims.json and masks.json rebuilt, and the old
esp32-seeed/images/ folder removed.
"""
import hashlib
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "esp32-seeed" / "images" / "cutouts"
DST = ROOT / "avian" / "assets" / "illustrations"

FILES = [
    "anser-caerulescens.png", "anser-caerulescens-2.png",
    "branta-hutchinsii.png", "branta-hutchinsii-2.png",
    "cygnus-columbianus.png", "cygnus-columbianus-2.png",
    "gymnorhinus-cyanocephalus.png", "gymnorhinus-cyanocephalus-2.png",
    "haemorhous-cassinii.png", "haemorhous-cassinii-2.png",
    "ictinia-mississippiensis.png", "ictinia-mississippiensis-2.png",
    "lanius-borealis.png", "lanius-borealis-2.png",
    "pica-hudsonia.png", "pica-hudsonia-2.png",
]


def md5(path):
    return hashlib.md5(path.read_bytes()).hexdigest()


def main():
    delete_source = "--delete-source" in sys.argv
    missing = [f for f in FILES if not (SRC / f).exists()]
    if missing:
        print(f"missing in {SRC}: {', '.join(missing)}")
        return 1
    for name in FILES:
        src, dst = SRC / name, DST / name
        shutil.copy2(src, dst)
        if md5(src) != md5(dst):
            print(f"copy mismatch: {name}")
            return 1
        print(f"copied {name}")
    slugs = [f[:-4] for f in FILES]
    subprocess.run(
        [sys.executable, "avian/scripts/build_masks.py", "--add", *slugs],
        cwd=ROOT, check=True,
    )
    print("After the tables rebuild, bump TABLE_VERSION in avian/frontend/apt.js")
    print("(r13 -> r14), and SKETCH_VERSION and IMG_VERSION (r12 -> r13),")
    print("since this is a regional rebuild, not a one-species correction.")
    import json
    dims = json.loads((ROOT / "avian/frontend/dims.json").read_text())
    print(f"dims.json now has {len(dims)} entries, expected 682")
    if len(dims) != 682:
        print("unexpected dims count, not deleting source")
        return 1
    if delete_source:
        shutil.rmtree(ROOT / "esp32-seeed" / "images")
        print("removed esp32-seeed/images/")
    else:
        print("run again with --delete-source to remove esp32-seeed/images/")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
