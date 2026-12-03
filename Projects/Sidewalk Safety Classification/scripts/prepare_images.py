"""Prepare the raw sidewalk photos for modeling.

Reads the original images (a folder or the course ``sidewalk.zip``), applies
the EXIF rotation, shrinks each image so its longer side is at most 320 px,
and writes them to ``data/images``. It also writes
``data/original_image_meta.csv`` with each original image's size, so the
exploration notebook can show how resolution differs between classes.

Usage
-----
    python scripts/prepare_images.py --src path/to/sidewalk.zip
    python scripts/prepare_images.py --src path/to/sidewalk_folder
"""
from __future__ import annotations

import argparse
import csv
import io
import zipfile
from pathlib import Path

from PIL import Image, ImageOps

MAX_SIDE = 320


def iter_images(src: Path):
    if src.suffix == ".zip":
        with zipfile.ZipFile(src) as z:
            for name in sorted(z.namelist()):
                base = Path(name).name
                if base.endswith(".jpg") and not base.startswith("._"):
                    yield base, z.read(name)
    else:
        for p in sorted(src.glob("*.jpg")):
            if not p.name.startswith("._"):
                yield p.name, p.read_bytes()


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", required=True, type=Path)
    ap.add_argument("--out", default=Path("data"), type=Path)
    args = ap.parse_args()

    img_dir = args.out / "images"
    img_dir.mkdir(parents=True, exist_ok=True)
    meta_rows = []
    for name, data in iter_images(args.src):
        im = Image.open(io.BytesIO(data))
        orientation = im.getexif().get(274, 1)
        meta_rows.append(
            [name, name.split("-")[0], im.size[0], im.size[1], len(data), orientation]
        )
        im = ImageOps.exif_transpose(im).convert("RGB")
        im.thumbnail((MAX_SIDE, MAX_SIDE))
        im.save(img_dir / name, quality=90)

    with open(args.out / "original_image_meta.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["filename", "label", "width", "height", "file_bytes", "exif_orientation"])
        w.writerows(meta_rows)
    print(f"Wrote {len(meta_rows)} images to {img_dir}")


if __name__ == "__main__":
    main()
