# -*- coding: utf-8 -*-
"""Shared paths and small helpers for the C15 experiment scaffold.

Everything here is standard library only, so the whole `exp/` tree runs on a bare
Python 3.9+ install with no network, except when a real model provider is used.
"""
import io
import json
import os
import re

EXP = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))          # ...\NLP期末\exp
PKG_ROOT = os.path.dirname(EXP)                                             # ...\NLP期末


def _find_workspace():
    """Walk up from here looking for a folder that holds 'NLP课' (the private source tree)."""
    here = EXP
    for _ in range(6):
        if os.path.isdir(os.path.join(here, "NLP课")):
            return here
        parent = os.path.dirname(here)
        if parent == here:
            break
        here = parent
    return os.path.dirname(PKG_ROOT)


WORKSPACE = os.environ.get("C15_WORKSPACE") or _find_workspace()

MANUSCRIPT_NAME = "第一卷・起源关：算法的初衷——善意如何通往深渊.md"

# The manuscript is never redistributed, so a checkout of the public repo has no copy of it.
# Resolution order: env var, the private workspace layout, then a plain file next to the code.
_CANDIDATES = [
    os.environ.get("C15_MANUSCRIPT", ""),
    os.path.join(WORKSPACE, "NLP课", "Lecture2", MANUSCRIPT_NAME),
    os.path.join(PKG_ROOT, "NLP课", "Lecture2", MANUSCRIPT_NAME),
    os.path.join(EXP, "data", "manuscript.md"),
]
MANUSCRIPT = next((p for p in _CANDIDATES if p and os.path.exists(p)), _CANDIDATES[1])

BEATS = os.path.join(EXP, "beats.json")
FROZEN = os.path.join(EXP, "frozen_heldout.json")
MAPPING = os.path.join(EXP, "mapping_rows.json")
PROMPTS = os.path.join(EXP, "prompts")
OUT = os.path.join(EXP, "out")
OUT_STUB = os.path.join(EXP, "out_stub")
RATINGS = os.path.join(EXP, "ratings.csv")


def read_text(path):
    return io.open(path, encoding="utf-8").read()


def read_json(path):
    return json.loads(read_text(path))


def write_json(path, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with io.open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=2)


def norm_ws(s):
    """Collapse whitespace so a quote can be matched across line breaks."""
    return re.sub(r"\s+", "", s or "")


def manuscript():
    if not os.path.exists(MANUSCRIPT):
        raise SystemExit(
            "manuscript not found. Set C15_MANUSCRIPT=<path> or place a copy at exp/data/manuscript.md. "
            "Searched: %s" % ", ".join(p for p in _CANDIDATES if p))
    return read_text(MANUSCRIPT)
