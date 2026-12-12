# -*- coding: utf-8 -*-
"""Run the whole 6 x 2 x 2 grid.

    python src/run.py --dry-run                 # list the 24 jobs, write nothing
    python src/run.py --provider stub           # exercise the harness, writes exp/out_stub/
    python src/run.py --provider openai --seeds 17,42

Budget is fixed in gen_pack.py (temperature 0.7, max_tokens 1600, at most 1 retry).
Concurrency is deliberately 1: the wall-clock numbers are part of the result.
"""
import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import FROZEN, OUT, OUT_STUB, read_json, write_json  # noqa: E402
import gen_pack  # noqa: E402


def jobs(seeds):
    frozen = read_json(FROZEN)["items"]
    ab = gen_pack.assigned_beats(len(frozen))
    out = []
    for idx, item in enumerate(frozen):
        for cond in ("A", "B"):
            for seed in seeds:
                out.append({"item": item, "cond": cond, "seed": seed, "assigned_beat": ab[idx]})
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--provider", default="stub", choices=["stub", "openai", "anthropic"])
    ap.add_argument("--seeds", default="17,42")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    seeds = [int(s) for s in a.seeds.split(",") if s.strip()]

    todo = jobs(seeds)
    if a.dry_run:
        for j in todo:
            print("%s  cond %s  seed %-3d  assigned_beat %02d  (%s)" % (
                j["item"]["id"], j["cond"], j["seed"], j["assigned_beat"], j["item"]["title_en"]))
        print("total: %d artifacts (6 items x 2 conditions x %d seeds)" % (len(todo), len(seeds)))
        return

    dest = OUT_STUB if a.provider == "stub" else OUT
    os.makedirs(dest, exist_ok=True)
    rows = []
    for n, j in enumerate(todo, 1):
        rec = gen_pack.run_one(j["cond"], j["item"], j["seed"], a.provider, j["assigned_beat"])
        path, _ = gen_pack.write_artifact(rec, j["item"], dest, stub=(a.provider == "stub"))
        rows.append({
            "artifact_id": os.path.basename(path).replace(".html", ""),
            "condition": j["cond"], "item": j["item"]["id"], "seed": j["seed"],
            "model": rec["model"], "seconds": rec["seconds"], "retries": rec["retries_used"],
            "validation_errors": rec["validation_errors"],
            "tokens": (rec.get("usage") or {}).get("total_tokens"),
        })
        print("[%02d/%02d] %s  %ss  errors=%s" % (
            n, len(todo), os.path.basename(path), rec["seconds"], len(rec["validation_errors"])))

    write_json(os.path.join(dest, "manifest.json"), {"provider": a.provider, "seeds": seeds, "rows": rows})
    print("\nwrote %d artifacts to %s" % (len(rows), dest))
    bad = [r for r in rows if r["validation_errors"]]
    print("validation failures: %d" % len(bad))


if __name__ == "__main__":
    main()
