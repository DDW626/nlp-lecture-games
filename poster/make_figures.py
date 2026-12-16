# -*- coding: utf-8 -*-
"""Downscale and colour-grade the screenshots to print-ready figure files.

Level shots live in NLP期末/ (taken while playing the levels on a 2.5k display); the chapter frame
comes from out/atlas/_shots/. A poster grid cell is 138 mm wide and the wide figure 279 mm, so
1500 px is 276 dpi at the cell size. Saved as JPEG at q88 to keep the PDF small.

The levels are dark by design (mean luminance ~15/255), which on white A0 paper reads as one black
rectangle from a metre away. Every figure is therefore graded for print: the black point is lifted
onto a dark teal so the panels stay readable, a gamma opens the midtones, and saturation is pushed
so the green / amber / red accents carry across the room. Nothing is redrawn or retouched.

    python poster/make_figures.py
"""
import os

import numpy as np
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))   # NLP期末
FIG = os.path.join(ROOT, "poster", "figures")
WIDTH = 1500
QUALITY = 88

# dst -> (source, lift RGB, gamma, saturation)
MAP = {
    "lvl_zuma.jpg": ("分词祖玛.png", (13, 34, 46), 0.60, 1.45),
    "lvl_syntax.jpg": ("句法树.png", (13, 34, 46), 0.60, 1.45),
    "lvl_corpus.jpg": ("语料-模型之眼.png", (13, 34, 46), 0.60, 1.45),
    "lvl_tfidf.jpg": ("TFIDF.png", (13, 34, 46), 0.60, 1.45),
    "lvl_bpe.jpg": ("BPE密信.png", (13, 34, 46), 0.60, 1.45),
    "lvl_tower.jpg": ("语言信号（类音游）.png", (13, 34, 46), 0.60, 1.45),
    "lvl_cosine.jpg": ("余弦相似度（向量防御）.png", (13, 34, 46), 0.60, 1.45),
    "fig_ch4.jpg": (os.path.join("..", "out", "atlas", "_shots", "rw_ch4_s02.png"), (8, 20, 16), 0.62, 1.35),
}


def grade(rgb, lift, gamma, sat):
    """rgb float 0..1 -> graded float 0..1 (shadow lift, gamma, saturation)."""
    floor = np.array(lift, np.float32) / 255.0
    out = floor + (1.0 - floor) * np.power(np.clip(rgb, 0.0, 1.0), gamma)
    luma = (0.2126 * out[..., 0] + 0.7152 * out[..., 1] + 0.0722 * out[..., 2])[..., None]
    out = luma + (out - luma) * sat
    return np.clip(out, 0.0, 1.0)


def main():
    os.makedirs(FIG, exist_ok=True)
    for dst in sorted(MAP):
        src, lift, gamma, sat = MAP[dst]
        p = os.path.normpath(os.path.join(ROOT, src))
        if not os.path.exists(p):
            print("missing:", src)
            continue
        im = Image.open(p).convert("RGB")
        w, h = im.size
        if w > WIDTH:
            im = im.resize((WIDTH, round(h * WIDTH / w)), Image.LANCZOS)
        arr = np.asarray(im, dtype=np.float32) / 255.0
        before = arr.reshape(-1, 3).mean(axis=0)
        arr = grade(arr, lift, gamma, sat)
        after = arr.reshape(-1, 3).mean(axis=0)
        out = os.path.join(FIG, dst)
        Image.fromarray((arr * 255.0 + 0.5).astype(np.uint8)).save(
            out, "JPEG", quality=QUALITY, optimize=True, progressive=True)
        print("%-22s %sx%s  mean RGB %3.0f/%3.0f/%3.0f -> %3.0f/%3.0f/%3.0f  %d KB" % (
            dst, w, h, before[0] * 255, before[1] * 255, before[2] * 255,
            after[0] * 255, after[1] * 255, after[2] * 255,
            os.path.getsize(out) // 1024))


if __name__ == "__main__":
    main()
