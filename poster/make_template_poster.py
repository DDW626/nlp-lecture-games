# -*- coding: utf-8 -*-
"""Fill the A2 template (Poster模板_LLM.pptx) with the C11 project.

Reads the untouched template, swaps every placeholder for real content and the four
pictures / two QR codes drawn by make_template_images.py, then saves

    poster/poster_template.pptx        (editable, opens in PowerPoint)
    poster/poster_template.pdf         (exported by PowerPoint; this is the one to upload)

    python poster/make_template_poster.py
"""
import os
import re
import subprocess

from copy import deepcopy

from pptx import Presentation
from pptx.util import Cm, Pt
from pptx.enum.text import PP_ALIGN

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)                       # NLP期末
TPL = os.path.join(ROOT, "Poster模板_LLM.pptx")
ASSETS = os.path.join(HERE, "tpl")
OUT_PPTX = os.path.join(HERE, "poster_template.pptx")
OUT_PDF = os.path.join(HERE, "poster_template.pdf")

A = "{http://schemas.openxmlformats.org/drawingml/2006/main}"
XML_SPACE = "{http://www.w3.org/XML/1998/namespace}space"

# ---------------------------------------------------------------- copy -------
TITLE = "One lecture, eleven games: a textbook unit you can play"
COURSE_BAND = "CSC5051 / CSC6052 / MDS5110   Natural Language Processing"
COURSE_FOOT = "NLP Course of CUHK-SZ"
AUTHORS = [
    [("Authors: ", True), ("WU Yunfei", False)],
    [("Student ID:", True), ("  26040297", False)],
    [("Email:", True), ("  davidwu0626@163.com", False)],
]

INTRO = [
    "This project turns one NLP lecture into something you can play. **One lecture, eleven "
    "games** is a five-chapter interactive serial — 21 minutes 51 seconds, 158 subtitle lines — "
    "built around **eleven playable levels** covering Lecture 2, *Linguistics Basics and Word "
    "Representation* (189 slides).",

    "Course brief C11 asks for a 60–90 second skit that teaches four to six target words "
    "through context. With the instructor's approval we scaled that principle to a whole unit: "
    "five chapters, one continuous story, eleven levels, and a **fourteen-rule design standard** "
    "written before any level was built.",

    "One rule made everything else hard: **the script is authored and frozen.** Every subtitle "
    "line must be traceable to the manuscript character for character; teaching may enter only "
    "through three kinds of gap the author left behind — an action written without detail, a "
    "thought written without process, a stretch of time skipped by the author.",

    "Seven levels are playable and four are timed lectures. Every playable level runs the same "
    "five beats, unlocks the next scene only after one complete round, and never explains a "
    "concept before the player has lost to something. A concept that fits none of the three gaps "
    "is not built: the mapping step refused two of twelve candidates.",

    "Everything runs offline: no page issues a network request and no page loads an audio file. "
    "Code, data and checkers: **github.com/DDW626/nlp-lecture-games**.",
]

# (model paragraph index, text) — 0 heading · 1 italic bullet · 2 padded body · 6 bullet body
METHOD = [
    (0, "I. The frozen script, and the three gaps where teaching may live"),
    (1, "Action written without detail"),
    (2, "a gesture, a look, a piece of business with no description: the moment a signed folder "
        "is closed, where lemma and surface form can be separated."),
    (1, "Thought written without process"),
    (2, "a decision whose reasoning is skipped: a name heard and understood as a person, where "
        "part of speech can be taught."),
    (1, "Time skipped by the author"),
    (2, "a night of waiting compressed into one sentence, where a frequency argument can be "
        "placed."),
    (0, "II. The five-beat loop"),
    (6, "Every playable level runs demonstrate → imitate → hit the wall → swap the tool → "
        "reverse. Beat 3 is mandatory: the input must genuinely fail, and only then does the "
        "explanation arrive. Beat 5 never prints the answer on the options."),
    (0, "III. Fourteen rules, enforced by script"),
    (6, "No story line may be rewritten. Every level names its concept in the header. A concept "
        "that fits none of the three gaps is not built — two of twelve were refused."),
]

RESULT_BODY = (
    "All 158 subtitle rows were re-read from the design documents and found in the delivered "
    "text: **0 violations**. Twelve concepts proposed, ten built, two refused — eleven pages, "
    "seven playable. A twelve-artifact pilot, one AI author and one AI judge, moved anchor fit "
    "from 3.0 to 5.0; it is **simulated, not experimental data**. Quiz released, not "
    "administered: no learning claim."
)

LABEL_LEVELS = "Seven playable levels — captured mid-round in the delivered build"
LABEL_EVID = "The evidence, and what it does not show"
QR_LABELS = ["Code & data", "Report (PDF)"]

TABLE_ROWS = [
    ("Design axis", "C11 brief", "This project"),
    ("Length", "60–90 seconds", "21:51, five chapters"),
    ("Targets", "4–6 target words", "12 concepts: 10 built, 2 refused"),
    ("Source", "one textbook passage", "Lecture 2, 189 slides"),
    ("Script", "written for the skit", "frozen: 158 lines, 0 rewritten"),
    ("Product", "one skit", "five chapters + 11 levels"),
    ("Evidence", "three measures", "fidelity · coverage · rubric"),
]


# ---------------------------------------------------------------- helpers ----
def shape(slide, num):
    pref = "Google Shape;%d;" % num
    for sh in slide.shapes:
        if sh.name.startswith(pref):
            return sh
    raise KeyError("shape %d not found" % num)


def rich(text):
    """'plain **bold** *italic*' -> [(text, bold, italic), ...]"""
    out = []
    for chunk in re.split(r"(\*\*.*?\*\*|\*.*?\*)", text):
        if not chunk:
            continue
        if chunk.startswith("**") and chunk.endswith("**"):
            out.append((chunk[2:-2], True, False))
        elif chunk.startswith("*") and chunk.endswith("*"):
            out.append((chunk[1:-1], False, True))
        else:
            out.append((chunk, False, False))
    return out


def _mk_run(model, text, b, i):
    r = deepcopy(model)
    rPr = r.find(A + "rPr")
    if rPr is not None:
        if b is not None:
            if b:
                rPr.set("b", "1")
            else:
                rPr.attrib.pop("b", None)
        if i is not None:
            if i:
                rPr.set("i", "1")
            else:
                rPr.attrib.pop("i", None)
    t = r.find(A + "t")
    t.text = text
    t.set(XML_SPACE, "preserve")
    return r


def rewrite(tf, specs):
    """Replace all paragraphs of `tf`.

    specs: list of (model_paragraph_index, [(text, bold, italic), ...]) where the run
    formatting is copied from the first run of that model paragraph.
    """
    body = tf._txBody
    old = body.findall(A + "p")
    models = [deepcopy(p) for p in old]
    for p in old:
        body.remove(p)
    for mi, runs in specs:
        p = deepcopy(models[mi])
        rs = p.findall(A + "r")
        model_run = deepcopy(rs[0]) if rs else None
        for tag in ("r", "br", "fld"):
            for e in p.findall(A + tag):
                p.remove(e)
        end = p.find(A + "endParaRPr")
        for (txt, b, i) in runs:
            if not txt:
                continue
            r = _mk_run(model_run, txt, b, i)
            if end is not None:
                end.addprevious(r)
            else:
                p.append(r)
        body.append(p)


def replace_picture(slide, sh, img_path):
    left, top, width, height = sh.left, sh.top, sh.width, sh.height
    el = sh._element
    new = slide.shapes.add_picture(img_path, left, top, width, height)
    nel = new._element
    el.addprevious(nel)          # keep the old z-order
    el.getparent().remove(el)
    return new


def set_border(cell, side, black):
    """Colour one cell border black (rule) or white (invisible)."""
    tcPr = cell._tc.find(A + "tcPr")
    ln = tcPr.find(A + "ln" + side)
    if ln is None:
        return
    for k in ln.iter():
        if k.tag.endswith("}srgbClr"):
            k.set("val", "000000" if black else "FFFFFF")


def set_cell(cell, text, model=None):
    """Set a table cell's text.

    Cells created by split() have no run of their own; when `model` is given the
    whole paragraph (paragraph props + run props) is cloned from it.
    """
    tf = cell.text_frame
    p = tf.paragraphs[0]
    p_el = p._p
    rs = p_el.findall(A + "r")
    if not rs and model is not None:
        mp = model.text_frame.paragraphs[0]._p
        newp = deepcopy(mp)
        mrs = newp.findall(A + "r")
        model_run = deepcopy(mrs[0])
        for x in mrs:
            newp.remove(x)
        end = newp.find(A + "endParaRPr")
        r = _mk_run(model_run, text, None, None)
        if end is not None:
            end.addprevious(r)
        else:
            newp.append(r)
        p_el.addprevious(newp)
        p_el.getparent().remove(p_el)
        return
    if rs:
        model_run = deepcopy(rs[0])
        for x in rs:
            p_el.remove(x)
        end = p_el.find(A + "endParaRPr")
        r = _mk_run(model_run, text, None, None)
        if end is not None:
            end.addprevious(r)
        else:
            p_el.append(r)
    # remove any extra paragraphs
    for extra in tf.paragraphs[1:]:
        extra._p.getparent().remove(extra._p)


def ensure_tcpr(cell, model_cell):
    """A split()-born cell has no <a:tcPr>; copy the model cell's for borders/margins."""
    tc = cell._tc
    if tc.find(A + "tcPr") is None:
        tc.append(deepcopy(model_cell._tc.find(A + "tcPr")))


# ---------------------------------------------------------------- build ------
def build():
    prs = Presentation(TPL)
    s = prs.slides[0]

    # --- header ---------------------------------------------------------
    rewrite(shape(s, 91).text_frame, [(0, [(COURSE_BAND, None, None)])])
    rewrite(shape(s, 94).text_frame, [(0, [(TITLE, None, None)])])

    a_sh = shape(s, 95)
    tf = a_sh.text_frame
    # template has an empty spacer paragraph 0, then 3 lines
    rewrite(tf, [(0, []),
                 (1, [(AUTHORS[0][0][0], True, None), (AUTHORS[0][1][0], False, None)]),
                 (2, [(AUTHORS[1][0][0], True, None), (AUTHORS[1][1][0], False, None)]),
                 (3, [(AUTHORS[2][0][0], True, None), (AUTHORS[2][1][0], False, None)])])

    rewrite(shape(s, 98).text_frame, [(0, [("Introduction", True, None)])])
    rewrite(shape(s, 100).text_frame, [(0, [("Methodology", True, None)])])
    rewrite(shape(s, 108).text_frame, [(0, [("Results", True, None)])])
    rewrite(shape(s, 114).text_frame, [(0, [("Motivation", True, None)])])
    rewrite(shape(s, 92).text_frame, [(0, [(COURSE_FOOT, None, None)])])

    # --- Introduction body ---------------------------------------------
    intro_specs = [(0, rich(t)) for t in INTRO]
    rewrite(shape(s, 99).text_frame, intro_specs)

    # --- Methodology body ----------------------------------------------
    rewrite(shape(s, 101).text_frame, [(mi, rich(t)) for mi, t in METHOD])

    # --- Results body: drop the 16 empty spacer paragraphs, move below the pictures
    rb = shape(s, 90)
    rewrite(rb.text_frame, [(15, rich(RESULT_BODY))])
    rb.top = Cm(53.05)
    rb.height = Cm(5.0)

    # --- captions over the two result pictures -------------------------
    l1 = shape(s, 112)
    l1.left, l1.width = Cm(21.84), Cm(19.04)
    l1.top = Cm(39.74)
    rewrite(l1.text_frame, [(0, [(LABEL_LEVELS, None, None)])])
    for p in l1.text_frame.paragraphs:
        p.alignment = PP_ALIGN.CENTER

    l2 = shape(s, 113)
    l2.left, l2.width = Cm(21.72), Cm(19.48)
    l2.top = Cm(47.46)
    rewrite(l2.text_frame, [(0, [(LABEL_EVID, None, None)])])
    for p in l2.text_frame.paragraphs:
        p.alignment = PP_ALIGN.CENTER

    # --- pictures -------------------------------------------------------
    replace_picture(s, shape(s, 109), os.path.join(ASSETS, "fig_method.png"))
    replace_picture(s, shape(s, 110), os.path.join(ASSETS, "fig_levels.png"))
    replace_picture(s, shape(s, 111), os.path.join(ASSETS, "fig_evidence.png"))
    replace_picture(s, shape(s, 115), os.path.join(ASSETS, "fig_motivation.png"))
    replace_picture(s, shape(s, 117), os.path.join(ASSETS, "qr_repo.png"))
    replace_picture(s, shape(s, 119), os.path.join(ASSETS, "qr_report.png"))

    # --- QR labels --------------------------------------------------------
    rewrite(shape(s, 118).text_frame, [(0, [(QR_LABELS[0], None, None)])])
    rewrite(shape(s, 120).text_frame, [(0, [(QR_LABELS[1], None, None)])])

    # --- comparison table: merge to 3 columns, rewrite every cell ---
    tbl = None
    for sh in s.shapes:
        if sh.has_table:
            tbl = sh.table
            break
    t = tbl
    # the template has two vertical merges in col 0 (rows 1-3, 4-6): split them first
    for r in (1, 4):
        c0 = t.cell(r, 0)
        if c0.is_merge_origin and c0.span_height > 1:
            c0.split()
    # merge col1+col2 and col3+col4 on every row -> 3 columns
    for r in range(len(t.rows)):
        t.cell(r, 1).merge(t.cell(r, 2))
        t.cell(r, 3).merge(t.cell(r, 4))

    # split() returns bare cells without tcPr; give them a (copied) one before styling
    for r in (2, 3, 5, 6):
        ensure_tcpr(t.cell(r, 0), t.cell(1, 0))

    set_cell(t.cell(0, 0), TABLE_ROWS[0][0])
    set_cell(t.cell(1, 0), TABLE_ROWS[1][0])
    for r in (2, 3, 4, 5, 6):
        set_cell(t.cell(r, 0), TABLE_ROWS[r][0], model=t.cell(1, 0))
    for r in range(len(TABLE_ROWS)):
        set_cell(t.cell(r, 1), TABLE_ROWS[r][1])
        set_cell(t.cell(r, 3), TABLE_ROWS[r][2])

    # after splitting the vertical merges every cell carries the origin's rules;
    # restore the template's look: horizontal rules only, at header / group / table edges
    top_rows, bot_rows = {0, 1, 4}, {0, 3, 6}
    for r in range(len(t.rows)):
        for c in (0, 1, 3):
            cell = t.cell(r, c)
            set_border(cell, "L", False)
            set_border(cell, "R", False)
            set_border(cell, "T", r in top_rows)
            set_border(cell, "B", r in bot_rows)

    prs.save(OUT_PPTX)
    print("saved", OUT_PPTX)


def export_pdf():
    ps = (
        "$ErrorActionPreference='Stop';"
        "$pp = New-Object -ComObject PowerPoint.Application;"
        "$p = $pp.Presentations.Open('%s', $true, $false, $false);"
        "$p.SaveAs('%s', 32); $p.Close(); $pp.Quit();" % (OUT_PPTX, OUT_PDF)
    )
    r = subprocess.run(["powershell", "-NoProfile", "-Command", ps],
                       capture_output=True, text=True, timeout=180)
    print("export rc", r.returncode, r.stderr.strip()[:300])
    print("pdf:", os.path.exists(OUT_PDF), os.path.getsize(OUT_PDF) if os.path.exists(OUT_PDF) else 0)


if __name__ == "__main__":
    build()
    export_pdf()
