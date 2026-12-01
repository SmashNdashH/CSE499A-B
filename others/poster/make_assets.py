"""Makes the poster's map pictures from the website's gallery files (T3_Website/public/data): each pair's before-photo,
after-photo, and our model's damage map drawn over the after-photo in the damage colours.
Mask classes: 0 background, 1 intact, 2 damaged, 3 destroyed.
    D:\\CSE499AB_project\\cse499\\Scripts\\python.exe others\\poster\\make_assets.py
"""
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
DATA = HERE.parents[1] / "Essential_task_delegation" / "T3_Website" / "public" / "data"
OUT = HERE / "assets"
OUT.mkdir(exist_ok=True)
COLOURS = {1: (60, 141, 90), 2: (226, 162, 27), 3: (195, 61, 46)}     # intact, damaged, destroyed


def overlay(photo, mask, alpha=0.62):
    img = np.asarray(photo.convert("RGB"), dtype=np.float32) * 0.55       # the photo dimmed, so the classes read
    m = np.asarray(mask)
    for c, rgb in COLOURS.items():
        sel = m == c
        img[sel] = img[sel] * (1 - alpha) + np.array(rgb, dtype=np.float32) * alpha
    return Image.fromarray(img.clip(0, 255).astype(np.uint8))


for pair, method in (("santa_rosa_wildfire_00000058", "before-after-unet"), ("turkey_earthquake0_post_380", "find-then-grade")):
    d = DATA / pair
    before, after = Image.open(d / "before.webp"), Image.open(d / "after.webp")
    mask = Image.open(d / "methods" / method / "mask.png").resize(after.size, Image.NEAREST)
    before.convert("RGB").save(OUT / f"{pair}_before.jpg", quality=92)
    after.convert("RGB").save(OUT / f"{pair}_after.jpg", quality=92)
    overlay(after, mask).save(OUT / f"{pair}_map.jpg", quality=92)
    print(pair, method, after.size, "classes", sorted(set(np.unique(np.asarray(mask)).tolist())))
