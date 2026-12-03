"""Shared helpers for the Sidewalk Safety Classification notebooks.

Labels
------
The positive class (1) is ``reported``: the sidewalk has a safety issue and
needs repair. The negative class (0) is ``closed``: the issue was resolved.
Images are named ``<label>-<case_id>.jpg``; a reported photo and its closed
photo share the same case id.
"""
from __future__ import annotations

import hashlib
import os
import random
from pathlib import Path

import numpy as np
import pandas as pd
import torch
from PIL import Image, ImageOps
from torch.utils.data import Dataset

LABELS = {"closed": 0, "reported": 1}
CLASS_NAMES = ["closed (repaired)", "reported (needs repair)"]

IMAGENET_MEAN = (0.485, 0.456, 0.406)
IMAGENET_STD = (0.229, 0.224, 0.225)


def seed_everything(seed: int = 42) -> None:
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(seed)


def get_device() -> torch.device:
    if torch.cuda.is_available():
        return torch.device("cuda")
    if getattr(torch.backends, "mps", None) and torch.backends.mps.is_available():
        return torch.device("mps")
    return torch.device("cpu")


def build_index(image_dir: str | Path) -> pd.DataFrame:
    """One row per image: filename, label, case_id, md5."""
    image_dir = Path(image_dir)
    rows = []
    for f in sorted(os.listdir(image_dir)):
        if not f.lower().endswith(".jpg") or f.startswith("._"):
            continue
        label_name, case = f[:-4].split("-")
        md5 = hashlib.md5((image_dir / f).read_bytes()).hexdigest()
        rows.append(
            {
                "filename": f,
                "label_name": label_name,
                "label": LABELS[label_name],
                "case_id": int(case),
                "md5": md5,
            }
        )
    return pd.DataFrame(rows)


def load_image(path: str | Path) -> Image.Image:
    """Open an image, apply its EXIF rotation and convert to RGB."""
    im = Image.open(path)
    im = ImageOps.exif_transpose(im)
    return im.convert("RGB")


class SidewalkDataset(Dataset):
    def __init__(self, df: pd.DataFrame, image_dir: str | Path, transform=None):
        self.df = df.reset_index(drop=True)
        self.image_dir = Path(image_dir)
        self.transform = transform

    def __len__(self) -> int:
        return len(self.df)

    def __getitem__(self, i):
        row = self.df.iloc[i]
        im = load_image(self.image_dir / row.filename)
        if self.transform is not None:
            im = self.transform(im)
        return im, int(row.label)
