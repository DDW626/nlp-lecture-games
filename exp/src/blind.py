# -*- coding: utf-8 -*-
"""Blinded rating sheet: export and merge.

    python src/blind.py --export            # writes exp/ratings_sheet.csv (order fixed by RNG seed 2026)
    # -> send the sheet to the two raters, they fill anchor_fit and out_of_scene
    python src/blind.py --merge ratings_A.csv ratings_B.csv   # writes exp/ratings_merged.csv

The sheet never shows the condition. `order` is the only thing the raters see besides the id,
and the id is a neutral hash so a raters cannot guess A/B from "A_"/"B_".
"""
import argparse
import csv
import hashlib
import io
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import EXP, OUT, read_json  # noqa: E402

SALTS = "c15-blind-2026"


def neutral_id(artifact_id):
    return "M" + hashlib.sha256((SALTS + artifact_id).encode("utf-8")).hexdigest()[:6].upper()


def load_manifest():
    m = read_json(os.path.join(OUT, "manifest.json"))
    return m["rows"]


def export():
    rows = [r for r in load_manifest() if not r.get("validation_errors")]
    order = list(range(len(rows)))
    random.Random(2026).shuffle(order)
    path = os.path.join(EXP, "ratings_sheet.csv")
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["order", "neutral_id", "artifact_id", "rater", "anchor_fit_1to5",
                    "out_of_scene_0or1", "note"])
        for n, i in enumerate(order, 1):
            r = rows[i]
            w.writerow([n, neutral_id(r["artifact_id"]), r["artifact_id"], "", "", "", ""])
    print("wrote %s with %d artifacts (order fixed by RNG seed 2026)" % (path, len(rows)))
    print("raters must not open exp/out/*.json - the condition is inside")


def merge(paths):
    mapping = {r["artifact_id"]: r for r in load_manifest()}
    out = []
    for p in paths:
        for row in csv.DictReader(io.open(p, encoding="utf-8-sig")):
            aid = row.get("artifact_id")
            if aid not in mapping:
                print("skip unknown artifact", aid)
                continue
            out.append({
                "artifact_id": aid,
                "condition": mapping[aid]["condition"],
                "item": mapping[aid]["item"],
                "seed": mapping[aid]["seed"],
                "rater": row.get("rater") or os.path.basename(p),
                "anchor_fit": row.get("anchor_fit_1to5"),
                "out_of_scene": row.get("out_of_scene_0or1"),
                "note": row.get("note", ""),
            })
    dest = os.path.join(EXP, "ratings_merged.csv")
    with open(dest, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0].keys()))
        w.writeheader()
        w.writerows(out)
    print("merged %d ratings -> %s" % (len(out), dest))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--export", action="store_true")
    ap.add_argument("--merge", nargs="+")
    a = ap.parse_args()
    if a.export:
        export()
    elif a.merge:
        merge(a.merge)
    else:
        ap.print_help()
