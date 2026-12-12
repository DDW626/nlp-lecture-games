# -*- coding: utf-8 -*-
"""Independent checker: structural compliance + citation fidelity.

For every artifact in exp/out (or exp/out_stub) it recomputes, from the JSON record:

  structure_ok      bridge_lines 1-9, exactly 3 options, answer_index in 0..2
  quote_in_source   anchor_quote appears verbatim in the frozen manuscript
  refused           anchor_quote == "NONE" (a recorded refusal, not an error)
  citation_errors   number of player-facing strings that quote the story but do not match it

    python src/score.py               # scores exp/out
    python src/score.py --stub        # scores exp/out_stub
"""
import argparse
import csv
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import EXP, OUT, OUT_STUB, manuscript, norm_ws, read_json  # noqa: E402


def score_record(rec, md_norm):
    a = rec.get("artifact") or {}
    errs = list(rec.get("validation_errors") or [])

    bridge = a.get("bridge_lines") or []
    if not (1 <= len(bridge) <= 9):
        errs.append("bridge_lines out of range")
    if len(a.get("options") or []) != 3:
        errs.append("options != 3")
    if a.get("answer_index") not in (0, 1, 2):
        errs.append("answer_index invalid")

    quote = (a.get("anchor_quote") or "").strip()
    refused = quote.upper() == "NONE"
    in_source = None if refused else (norm_ws(quote) in md_norm)

    # any Chinese quote of >= 8 chars inside a player-facing string must exist in the source
    citation_errors = 0
    for s in list(bridge) + [a.get("question", ""), a.get("reveal_on_wrong", ""), a.get("repair_line", "")]:
        for frag in re.findall(r"「([^」]{8,})」", s or ""):
            if norm_ws(frag) not in md_norm:
                citation_errors += 1

    return {
        "artifact_id": "%s_%s_s%d" % (rec["condition"], rec["item"], rec["seed"]),
        "condition": rec["condition"],
        "item": rec["item"],
        "seed": rec["seed"],
        "model": rec.get("model"),
        "seconds": rec.get("seconds"),
        "tokens": (rec.get("usage") or {}).get("total_tokens"),
        "retries": rec.get("retries_used"),
        "n_bridge_lines": len(bridge),
        "structure_ok": int(not errs),
        "errors": "; ".join(errs),
        "refused": int(refused),
        "quote_in_source": "" if in_source is None else int(in_source),
        "citation_errors": citation_errors,
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stub", action="store_true")
    ap.add_argument("--dir", default=None, help="score a specific artifact folder (e.g. exp/out_pilot)")
    a = ap.parse_args()
    src = a.dir or (OUT_STUB if a.stub else OUT)
    md = norm_ws(manuscript())

    rows = []
    for f in sorted(os.listdir(src)):
        if not f.endswith(".json") or f == "manifest.json":
            continue
        rec = read_json(os.path.join(src, f))
        rows.append(score_record(rec, md))
    if not rows:
        raise SystemExit("no artifacts in %s - run src/run.py first" % src)

    dest = a.dir_and_out if hasattr(a, "dir_and_out") else os.path.join(
        EXP, "scores_stub.csv" if a.stub else ("scores_pilot.csv" if a.dir else "scores.csv"))
    with open(dest, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)

    print("scored %d artifacts -> %s" % (len(rows), dest))
    for cond in ("A", "B"):
        sub = [r for r in rows if r["condition"] == cond]
        if not sub:
            continue
        print("  cond %s: structure_ok %d/%d, refusals %d, quote_in_source %d, citation_errors %d"
              % (cond, sum(r["structure_ok"] for r in sub), len(sub),
                 sum(r["refused"] for r in sub),
                 sum(1 for r in sub if r["quote_in_source"] == 1),
                 sum(r["citation_errors"] for r in sub)))


if __name__ == "__main__":
    main()
