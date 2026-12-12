# -*- coding: utf-8 -*-
"""Cut the frozen manuscript into 18 evenly spaced beats.

Both conditions see exactly the same beat list, so the beat list is not a variable.

    python src/beats.py            # writes exp/beats.json, prints a summary
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import BEATS, manuscript, write_json  # noqa: E402

N_BEATS = 18
MIN_BLOCK = 60


def blocks(md):
    """Paragraphs = blank-line separated blocks; drop headings, tables, rules, bold labels."""
    out = []
    for block in re.split(r"\n\s*\n", md):
        b = block.strip()
        if not b:
            continue
        first = b.split("\n")[0].strip()
        if first.startswith("#") or first.startswith("|") or first.startswith("---"):
            continue
        if re.fullmatch(r"\*{1,2}[^*]+\*{1,2}：?", first):
            continue
        flat = re.sub(r"\s+", "", b)
        if len(flat) < MIN_BLOCK:
            continue
        out.append(b)
    return out


def first_clause(text, limit=110):
    """Keep up to `limit` characters, preferring to stop on a sentence boundary."""
    flat = re.sub(r"\s+", "", text)
    flat = re.sub(r"\*{1,3}", "", flat)
    if len(flat) <= limit:
        return flat
    window = flat[:limit]
    best = -1
    for sep in ("。", "？", "！", "，", "；"):
        i = window.rfind(sep)
        if i > best:
            best = i
    if best >= limit // 3:
        return window[:best + 1]
    return window + "…"


def build():
    ps = blocks(manuscript())
    if len(ps) < N_BEATS:
        raise SystemExit("manuscript has only %d usable paragraphs" % len(ps))
    step = len(ps) / float(N_BEATS)
    beats = []
    for i in range(N_BEATS):
        idx = int(i * step)
        beats.append({
            "index": i,
            "source_block": idx,
            "summary": first_clause(ps[idx]),
            "chars": len(re.sub(r"\s+", "", ps[idx])),
        })
    write_json(BEATS, {
        "schema": "beats/1",
        "n": N_BEATS,
        "source_blocks": len(ps),
        "sampling": "one block every source_blocks/18 blocks, in manuscript order",
        "beats": beats,
    })
    return beats


if __name__ == "__main__":
    b = build()
    print("wrote %s with %d beats (from %d paragraphs)" % (BEATS, len(b), b and 0 or 0))
    for x in b:
        print("[%02d] %s" % (x["index"], x["summary"]))
