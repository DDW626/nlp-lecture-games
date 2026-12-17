# -*- coding: utf-8 -*-
"""Pictures for the A2 template poster (Poster模板_LLM.pptx).

Four figures + two QR codes, drawn at 200 dpi to the exact placeholder size the
template gives them, so PowerPoint drops them in 1:1:

    fig_motivation.png  19.48 x 12.89 cm  (1534 x 1015)
    fig_method.png      19.74 x  8.62 cm  (1554 x  679)
    fig_levels.png      19.04 x  6.27 cm  (1499 x  494)
    fig_evidence.png    19.48 x  4.17 cm  (1544 x  330)
    qr_repo.png / qr_report.png            500 x 500

Run:  python poster/make_template_images.py
"""
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT = os.path.join(HERE, "tpl")
FIGS = os.path.join(HERE, "figures")
FONTS = r"C:\Windows\Fonts"
LECTURE_PDF = os.path.join(ROOT, "..", "NLP课", "Lecture2",
                           "Lecture 2：Linguistics Basics and Word Representation.pdf")

PURPLE = (112, 48, 160)
ORANGE = (230, 122, 15)
GOLD = (230, 164, 15)
PALE = (243, 232, 170)
INK = (26, 26, 26)
GREY = (108, 108, 108)
LIGHTLINE = (214, 204, 228)
CREAM = (255, 251, 236)
MUSTARD = (255, 236, 168)

_fc = {}


def F(name, size):
    k = (name, size)
    if k not in _fc:
        _fc[k] = ImageFont.truetype(os.path.join(FONTS, name), size)
    return _fc[k]


def la(d, x, y, s, font, fill=INK, anchor="la"):
    d.text((x, y), s, font=font, fill=fill, anchor=anchor)


def fit(name, size, text, maxw, tracking=0.0):
    """Largest font <= size whose tracked text fits in maxw."""
    while size > 8:
        f = F(name, size)
        if sum(f.getlength(c) for c in text) + tracking * max(0, len(text) - 1) <= maxw:
            return f
        size -= 1
    return F(name, size)


def tracked(d, x, y, s, font, fill=INK, tracking=1.0, anchor="l"):
    """Draw text with letter-spacing; y is the top (anchor 'la')."""
    ws = [font.getlength(ch) for ch in s]
    total = sum(ws) + tracking * max(0, len(s) - 1)
    if anchor == "c":
        x -= total / 2.0
    elif anchor == "r":
        x -= total
    for ch, w in zip(s, ws):
        d.text((x, y), ch, font=font, fill=fill)
        x += w + tracking
    return total


def arrow(d, x0, x1, y, color, shaft=7, head=26, headlen=26):
    """Filled right-pointing arrow from x0 to x1 centred on y."""
    xm = x1 - headlen
    d.rectangle([x0, y - shaft // 2, xm, y + shaft // 2], fill=color)
    d.polygon([(xm, y - head // 2), (xm, y + head // 2), (x1, y)], fill=color)


def cover(im, w, h):
    """Cover-fit (crop to fill) an image to w x h."""
    sw, sh = im.size
    s = max(w / sw, h / sh)
    nw, nh = int(round(sw * s)), int(round(sh * s))
    out = im.resize((nw, nh), Image.LANCZOS)
    x = (nw - w) // 2
    y = (nh - h) // 2
    return out.crop((x, y, x + w, y + h))


# =============================================================================
# 1. Methodology — the pipeline + the five-beat loop        (1554 x 679)
# =============================================================================
def fig_method():
    W, H = 1554, 679
    im = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(im)

    boxes = [
        ("01 · THE SOURCE", "Manuscript",
         ["11,018 CJK characters", "authored once,", "never rewritten"]),
        ("02 · WHERE TEACHING LIVES", "Three gaps",
         ["action · thought · time", "", "(a gap the author left)"]),
        ("03 · THE MAPPING STEP", "12 → 10 → 2",
         ["proposed · built", "· refused", ""]),
        ("04 · THE BUILD", "11 levels",
         ["7 playable levels", "+ 4 timed lectures", ""]),
    ]
    n = len(boxes)
    margin = 20
    gap = 52
    bw = (W - 2 * margin - (n - 1) * gap) // n
    y0, bh = 18, 262
    for i, (tag, head, body) in enumerate(boxes):
        x0 = margin + i * (bw + gap)
        d.rounded_rectangle([x0, y0, x0 + bw, y0 + bh], radius=18,
                            fill=CREAM, outline=GOLD, width=3)
        tracked(d, x0 + 20, y0 + 18, tag, fit("arialbd.ttf", 19, tag, bw - 40, 1.4), ORANGE,
                tracking=1.4)
        la(d, x0 + 20, y0 + 62, head, fit("arialbd.ttf", 40, head, bw - 40), INK)
        yy = y0 + 128
        for line in body:
            if line:
                la(d, x0 + 20, yy, line, F("arial.ttf", 23), (64, 64, 64))
            yy += 30
        if i < n - 1:
            arrow(d, x0 + bw + 10, x0 + bw + gap - 10, y0 + bh // 2, PURPLE,
                  shaft=7, head=26, headlen=26)

    # five-beat strip
    la(d, 24, 314, "THE LOOP", F("arialbd.ttf", 22), PURPLE)
    la(d, 148, 314, "— every playable level runs the same five beats", F("arial.ttf", 22), INK)

    beats = [
        ("01", ["demonstrate"], "the teaching voice", False),
        ("02", ["imitate"], "the player", False),
        ("03", ["hit the", "wall"], "the player · mandatory", True),
        ("04", ["swap the", "tool"], "the teaching voice", False),
        ("05", ["reverse"], "the player", False),
    ]
    m2, g2 = 24, 30
    cw = (W - 2 * m2 - 4 * g2) // 5
    cy, ch = 362, 292
    for i, (num, lines, who, hot) in enumerate(beats):
        x0 = m2 + i * (cw + g2)
        fill = MUSTARD if hot else "white"
        outline = ORANGE if hot else (176, 150, 210)
        d.rounded_rectangle([x0, cy, x0 + cw, cy + ch], radius=16,
                            fill=fill, outline=outline, width=5 if hot else 3)
        la(d, x0 + 18, cy + 16, num, F("arialbd.ttf", 28), ORANGE if hot else PURPLE)
        fw = F("arialbd.ttf", 34)
        if len(lines) == 1:
            la(d, x0 + cw / 2, cy + 110, lines[0], fw, INK, anchor="ma")
        else:
            la(d, x0 + cw / 2, cy + 88, lines[0], fw, INK, anchor="ma")
            la(d, x0 + cw / 2, cy + 134, lines[1], fw, INK, anchor="ma")
        if hot:
            la(d, x0 + cw / 2, cy + 208, "no explanation yet", F("arialbd.ttf", 21),
               ORANGE, anchor="ma")
        la(d, x0 + cw / 2, cy + 250, who, F("arial.ttf", 21), GREY, anchor="ma")

    im.save(os.path.join(OUT, "fig_method.png"))
    print("fig_method", im.size)


# =============================================================================
# 2. Motivation — slide 73 vs the Syntax-tree level          (1534 x 1015)
# =============================================================================
def _slide_png(page_no, target_w=1100):
    import pymupdf
    doc = pymupdf.open(LECTURE_PDF)
    page = doc[page_no - 1]
    z = target_w / page.rect.width
    pix = page.get_pixmap(matrix=pymupdf.Matrix(z, z))
    img = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
    return img


def fig_motivation():
    W, H = 1534, 1015
    im = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(im)

    tracked(d, 44, 22, "LECTURE 2 — AS DELIVERED", F("arialbd.ttf", 23), PURPLE, tracking=2.0)
    tracked(d, 1490, 22, "THE GAME — AS PLAYED", F("arialbd.ttf", 23), PURPLE,
            tracking=2.0, anchor="r")
    d.line([44, 66, 1490, 66], fill=LIGHTLINE, width=2)

    fw, fh = 660, 371
    lx, rx, fy = 44, 830, 88
    slide = _slide_png(73, fw).resize((fw, fh), Image.LANCZOS)
    im.paste(slide, (lx, fy))
    lvl = cover(Image.open(os.path.join(FIGS, "lvl_syntax.jpg")).convert("RGB"), fw, fh)
    im.paste(lvl, (rx, fy))
    for x in (lx, rx):
        d.rectangle([x, fy, x + fw - 1, fy + fh - 1], outline=(185, 185, 185), width=2)

    arrow(d, lx + fw + 16, rx - 14, fy + fh // 2, PURPLE, shaft=12, head=40, headlen=40)

    la(d, lx, fy + fh + 18, "Slide 73 of 189", F("arialbd.ttf", 32), INK)
    la(d, lx, fy + fh + 58, "parse tree: shown once, to be read", F("arial.ttf", 26), GREY)
    la(d, rx, fy + fh + 18, "Level 4 of 11", F("arialbd.ttf", 32), INK)
    la(d, rx, fy + fh + 58, "syntax tree: built by the player from the words up",
       F("arial.ttf", 26), GREY)

    # the principle
    d.line([44, 610, 1490, 610], fill=LIGHTLINE, width=2)
    la(d, W / 2, 632,
       "“No item may be demonstrated by the narrator alone.”",
       F("timesbi.ttf", 50), PURPLE, anchor="ma")
    la(d, W / 2, 712,
       "C11's 60–90 s skit, scaled to a whole lecture with the instructor's approval",
       F("arial.ttf", 27), GREY, anchor="ma")

    # by-the-numbers strip
    d.rectangle([0, 790, W, H], fill=MUSTARD)
    d.line([0, 790, W, 790], fill=GOLD, width=3)
    stats = [("189", "slides in the deck"), ("5", "chapters, one story"),
             ("21:51", "runtime"), ("158", "subtitle lines"),
             ("11", "levels · 7 playable")]
    cw = W // 5
    for i, (num, lab) in enumerate(stats):
        cx = cw * i + cw // 2
        la(d, cx, 824, num, F("arialbd.ttf", 66), PURPLE, anchor="ma")
        la(d, cx, 918, lab, F("arial.ttf", 24), INK, anchor="ma")
        if i:
            d.line([cw * i, 812, cw * i, H - 24], fill=(215, 190, 110), width=2)

    im.save(os.path.join(OUT, "fig_motivation.png"))
    print("fig_motivation", im.size)


# =============================================================================
# 3. Results — six levels in play                            (1499 x 494)
# =============================================================================
LEVEL_TILES = [
    ("lvl_zuma.jpg", "01", "Tokenisation Zuma"),
    ("lvl_bpe.jpg", "02", "BPE cipher"),
    ("lvl_tower.jpg", "03", "Language signal tower"),
    ("lvl_syntax.jpg", "04", "Syntax tree"),
    ("lvl_tfidf.jpg", "05", "TF-IDF console"),
    ("lvl_cosine.jpg", "06", "Vector defence"),
    ("lvl_corpus.jpg", "07", "Corpus assembly"),
]


def _tile(im, d, x, y, tw, th, fn, num, name, fs):
    shot = cover(Image.open(os.path.join(FIGS, fn)).convert("RGB"), tw, th)
    im.paste(shot, (x, y))
    band = Image.new("RGBA", (tw, 38), (6, 12, 16, 205))
    im.paste(band.convert("RGB"), (x, y + th - 38), band.split()[3])
    la(d, x + 10, y + th - 36, num, F("arialbd.ttf", fs), (255, 210, 120))
    la(d, x + 10 + fs + 8, y + th - 36, name, F("arialbd.ttf", fs), (240, 246, 250))


def fig_levels():
    """Seven playable levels: four on top (371x209), three below (495x277)."""
    W, H = 1499, 494
    im = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(im)
    r1, r2 = 372, 495
    for i in range(4):
        x = round(i * (W - r1) / 3)
        fn, num, name = LEVEL_TILES[i]
        _tile(im, d, x, 0, r1, 209, fn, num, name, 20)
    for i in range(3):
        x = round(i * (W - r2) / 2)
        fn, num, name = LEVEL_TILES[4 + i]
        _tile(im, d, x, 217, r2, 277, fn, num, name, 23)
    im.save(os.path.join(OUT, "fig_levels.png"))
    print("fig_levels", im.size)


# =============================================================================
# 4. Results — the numbers strip                             (1544 x 330)
# =============================================================================
def fig_evidence():
    W, H = 1544, 330
    im = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(im)

    for x in (515, 1029):
        d.line([x, 20, x, H - 20], fill=(224, 214, 190), width=2)

    pad, pw = 26, 463

    # 1 fidelity
    tracked(d, pad, 24, "FIDELITY TO THE SOURCE", F("arialbd.ttf", 22), ORANGE, tracking=1.6)
    la(d, pad, 64, "158 / 0", fit("arialbd.ttf", 104, "158 / 0", pw), INK)
    la(d, pad, 200, "subtitle lines · violations", fit("arialbd.ttf", 27, "subtitle lines · violations", pw), INK)
    la(d, pad, 242, "5 chapters, every row re-read in order", fit("arial.ttf", 22, "5 chapters, every row re-read in order", pw), GREY)
    la(d, pad, 274, "dramatising cost no word", F("arial.ttf", 22), GREY)

    # 2 coverage
    tracked(d, 540, 24, "COVERAGE", F("arialbd.ttf", 22), ORANGE, tracking=1.6)
    la(d, 540, 64, "12 → 10 → 2", fit("arialbd.ttf", 82, "12 → 10 → 2", pw), INK)
    la(d, 540, 200, "proposed · built · refused", fit("arialbd.ttf", 27, "proposed · built · refused", pw), INK)
    la(d, 540, 242, "11 pages = 7 playable + 4 timed", F("arial.ttf", 22), GREY)
    la(d, 540, 274, "the refusal is the honest output", F("arial.ttf", 22), GREY)

    # 3 pilot
    tracked(d, 1054, 26, "PILOT — SIMULATED, NOT EXPERIMENTAL DATA",
            fit("arialbd.ttf", 22, "PILOT — SIMULATED, NOT EXPERIMENTAL DATA", pw, 1.2),
            ORANGE, tracking=1.2)
    la(d, 1054, 64, "3.0 → 5.0", fit("arialbd.ttf", 82, "3.0 → 5.0", pw), INK)
    la(d, 1054, 200, "anchor fit · 12 artifacts", fit("arialbd.ttf", 27, "anchor fit · 12 artifacts", pw), INK)
    la(d, 1054, 242, "out-of-scene 3/6 → 0/6", F("arial.ttf", 22), GREY)
    la(d, 1054, 274, "one AI author, one AI judge — estimates nothing", fit("arial.ttf", 22, "one AI author, one AI judge — estimates nothing", pw), GREY)

    im.save(os.path.join(OUT, "fig_evidence.png"))
    print("fig_evidence", im.size)


# =============================================================================
# 5. QR codes
# =============================================================================
def qrs():
    import qrcode
    targets = [
        ("qr_repo.png", "https://github.com/DDW626/nlp-lecture-games"),
        ("qr_report.png", "https://github.com/DDW626/nlp-lecture-games/blob/main/report/report.pdf"),
    ]
    for fn, url in targets:
        q = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_M, border=0)
        q.add_data(url)
        q.make(fit=True)
        m = q.get_matrix()
        n = len(m)
        size = 500
        box = size // (n + 8)
        img = Image.new("RGB", (size, size), "white")
        d = ImageDraw.Draw(img)
        off = (size - n * box) // 2
        for r in range(n):
            for c in range(n):
                if m[r][c]:
                    d.rectangle([off + c * box, off + r * box,
                                 off + (c + 1) * box - 1, off + (r + 1) * box - 1], fill="black")
        img.save(os.path.join(OUT, fn))
        print(fn, n, "modules", box, "px")


def main():
    os.makedirs(OUT, exist_ok=True)
    fig_method()
    fig_motivation()
    fig_levels()
    fig_evidence()
    qrs()


if __name__ == "__main__":
    main()
