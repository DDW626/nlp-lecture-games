# -*- coding: utf-8 -*-
"""Downscale the screenshots to print-ready figure files.

Level shots live in NLP期末/ (taken while playing the levels on a 2.5k display); the chapter frame
comes from out/atlas/_shots/. A poster grid cell is 138 mm wide and the wide figure 279 mm, so
1500 px is 276 dpi at the cell size. Saved as JPEG at q88 to keep the PDF small.

    python poster/make_figures.py
"""
import io
import os
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))   # NLP期末
FIG = os.path.join(ROOT, "poster", "figures")
WIDTH = 1500
QUALITY = 88

MAP = {
    "分词祖玛.png": "lvl_zuma.jpg",
    "句法树.png": "lvl_syntax.jpg",
    "语料-模型之眼.png": "lvl_corpus.jpg",
    "TFIDF.png": "lvl_tfidf.jpg",
    "BPE密信.png": "lvl_bpe.jpg",
    "语言信号（类音游）.png": "lvl_tower.jpg",
    "余弦相似度（向量防御）.png": "lvl_cosine.jpg",
    os.path.join("..", "out", "atlas", "_shots", "rw_ch4_s02.png"): "fig_ch4.jpg",
}


def main():
    os.makedirs(FIG, exist_ok=True)
    for src, dst in MAP.items():
        p = os.path.normpath(os.path.join(ROOT, src))
        if not os.path.exists(p):
            print("missing:", src)
            continue
        im = Image.open(p).convert("RGB")
        w, h = im.size
        if w > WIDTH:
            im = im.resize((WIDTH, round(h * WIDTH / w)), Image.LANCZOS)
        out = os.path.join(FIG, dst)
        im.save(out, "JPEG", quality=QUALITY, optimize=True, progressive=True)
        print("%-28s %sx%s -> %s  %d KB" % (src, w, h, dst, os.path.getsize(out) // 1024))


if __name__ == "__main__":
    main()
