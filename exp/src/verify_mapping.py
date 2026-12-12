# -*- coding: utf-8 -*-
"""Check every condition-B anchor against the frozen manuscript.

A row passes when its `anchor_sentence` appears character-for-character in the manuscript
(whitespace ignored). `"NONE"` is a legitimate, recorded refusal.

    python src/verify_mapping.py
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import MAPPING, manuscript, norm_ws, read_json  # noqa: E402


def main():
    md = norm_ws(manuscript())
    rows = read_json(MAPPING)["rows"]
    ok = refused = bad = 0
    print("%-4s %-10s %s" % ("item", "status", "anchor"))
    for item, row in rows.items():
        q = (row.get("anchor_sentence") or "").strip()
        if q.upper() == "NONE":
            refused += 1
            print("%-4s %-10s %s" % (item, "REFUSED", "-"))
            continue
        if norm_ws(q) in md:
            ok += 1
            print("%-4s %-10s %s" % (item, "VERBATIM", q[:46]))
        else:
            bad += 1
            print("%-4s %-10s %s" % (item, "MISSING", q[:46]))
    print("\n%d verbatim, %d refused, %d missing" % (ok, refused, bad))
    sys.exit(0 if bad == 0 else 1)


if __name__ == "__main__":
    main()
