# exp/ — the mapping comparison

Six held-out concepts × two conditions × two seeds = **24 artifacts**. Everything here is
standard-library Python; no network except the model call itself.

> **Status.** The grid has **not been run**. What exists is (a) the scaffold, exercised end to end on
> a stub model, and (b) a **pilot** in `pilot/` where one AI assistant wrote and scored 12 artifacts.
> The pilot is labelled everywhere and is not evidence.

## Files

| file | role |
|---|---|
| `frozen_heldout.json` | the six held-out concepts, frozen 2026-12-12, each checked against the 189-slide deck |
| `mapping_rows.json` | condition-B rows (anchor sentence, artifact form, teaching exit) |
| `beats.json` | the 18 beats sampled from the manuscript; identical in both conditions |
| `prompts/cond_A.md` | prompt with a mechanical slot assignment (baseline) |
| `prompts/cond_B.md` | prompt with the human-authored mapping row |
| `src/beats.py` | rebuild `beats.json` from the manuscript |
| `src/gen_pack.py` | fill the prompt, call the model, validate, render a single-file HTML artifact |
| `src/run.py` | the 24-job grid |
| `src/score.py` | structure + citation fidelity + cost, writes `scores.csv` |
| `src/blind.py` | shuffle and export the rating sheet; merge the filled sheets |
| `src/report.py` | the tables that go into the report |
| `src/verify_mapping.py` | every anchor must appear character-for-character in the manuscript |
| `src/pilot_build.py` | expand `pilot/artifacts.json` into scoreable records + a blind sheet |
| `pilot/` | the simulated run, its scores and its own README |
| `quiz/quiz.md` | the 10-item transfer quiz — released, never administered |

## Order of operations (real run)

```bash
python src/beats.py                       # 1. rebuild the beat list (only if the manuscript changes)
python src/verify_mapping.py              # 2. prove condition B's anchors are real
python src/gen_pack.py --check-prompts    # 3. prove A and B differ only in the mapping block
python src/run.py --dry-run               # 4. see the 24 jobs
python src/run.py --provider stub         # 5. exercise the harness (writes out_stub/, never out/)
python src/run.py --provider openai       # 6. the real run (or --provider anthropic)
python src/score.py                       # 7. automatic checks + cost
python src/blind.py --export              # 8. hand the sheet to two raters
python src/blind.py --merge a.csv b.csv   # 9. merge
python src/report.py                      # 10. tables
```

## Pilot (already run, simulated)

```bash
python src/pilot_build.py                 # 12 artifacts -> exp/out_pilot/
python src/score.py --dir exp/out_pilot   # -> exp/scores_pilot.csv
python src/report.py --scores exp/scores_pilot.csv --ratings pilot/ratings.csv \
                     --out pilot/results.md
```

## Non-negotiable details

- **Budget is part of the treatment.** `temperature 0.7`, `max_tokens 1600`, at most one retry.
  Do not tune these between conditions.
- **`out_stub/` and `out_pilot/` are never analysed as data.** Stub artifacts carry a visible
  `STUB — NOT EXPERIMENTAL DATA` badge.
- **Blinding is by hash.** Raters see `M######` / `P######` ids and a shuffled sheet, never `cond_A`.
- **Refusals are data.** `anchor_quote == "NONE"` is a legitimate outcome and is counted, not dropped.
