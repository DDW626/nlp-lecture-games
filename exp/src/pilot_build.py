# -*- coding: utf-8 -*-
"""Expand the PILOT artifacts into the same record format the experiment uses.

    python src/pilot_build.py            # writes exp/out_pilot/*.json + *.html and a blind sheet

Everything produced here is labelled PILOT. The artifacts were authored by an AI assistant in a
single pass; there is no model id, no token count and no reproducibility claim.
"""
import hashlib
import io
import json
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import EXP, read_json, write_json  # noqa: E402
import gen_pack  # noqa: E402

SRC = os.path.join(EXP, "pilot", "artifacts.json")
DEST = os.path.join(EXP, "out_pilot")
SHEET = os.path.join(EXP, "pilot", "blind_sheet.csv")
SALT = "c15-pilot-2026"


def neutral(aid):
    return "P" + hashlib.sha256((SALT + aid).encode("utf-8")).hexdigest()[:6].upper()


def main():
    data = read_json(SRC)
    frozen = {i["id"]: i for i in read_json(os.path.join(EXP, "frozen_heldout.json"))["items"]}
    os.makedirs(DEST, exist_ok=True)

    rows = []
    for rec in data["records"]:
        item = frozen[rec["item"]]
        obj = rec["artifact"]
        errs = gen_pack.validate(obj)
        record = {
            "schema": "artifact/1",
            "condition": rec["condition"],
            "item": rec["item"],
            "seed": rec.get("seed", 17),
            "provider": "assistant-pilot",
            "model": "AI assistant (Copilot in VS Code) 2026-12-12",
            "temperature": None,
            "max_tokens": None,
            "retries_used": 0,
            "seconds": None,
            "usage": {},
            "prompt_sha256": None,
            "prompt": "(not run through a model; authored directly - see pilot/artifacts.json)",
            "raw_response": None,
            "artifact": obj,
            "validation_errors": errs,
            "pilot": True,
        }
        aid = "%s_%s_s%d" % (rec["condition"], rec["item"], record["seed"])
        write_json(os.path.join(DEST, aid + ".json"), record)
        html = gen_pack.render(obj, item, "PILOT · seed %d · authored, not generated" % record["seed"],
                               aid, stub=True)
        io.open(os.path.join(DEST, aid + ".html"), "w", encoding="utf-8").write(html)
        rows.append({"artifact_id": aid, "condition": rec["condition"], "item": rec["item"],
                     "neutral_id": neutral(aid), "errors": errs})

    order = list(range(len(rows)))
    random.Random(2026).shuffle(order)
    lines = ["order,neutral_id,artifact_id,rater,anchor_fit_1to5,out_of_scene_0or1,note"]
    for n, i in enumerate(order, 1):
        r = rows[i]
        lines.append("%d,%s,%s,,,," % (n, r["neutral_id"], r["artifact_id"]))
    io.open(SHEET, "w", encoding="utf-8").write("\n".join(lines) + "\n")

    write_json(os.path.join(EXP, "pilot", "manifest.json"), {
        "kind": data["kind"], "reproducible": False, "n": len(rows), "rows": rows})
    bad = [r for r in rows if r["errors"]]
    print("wrote %d pilot artifacts to %s" % (len(rows), DEST))
    print("validation failures: %d %s" % (len(bad), [(b["artifact_id"], b["errors"]) for b in bad]))
    print("blind sheet -> %s" % SHEET)


if __name__ == "__main__":
    main()
