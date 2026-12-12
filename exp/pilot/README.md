# Pilot run — simulated, and why it is here

**Read this before quoting any number from `results.md`.**

## What it is

Twelve artifacts (6 held-out concepts × 2 conditions × 1 seed) written by an AI assistant in a single
pass, then scored against the anchor-fit rubric by the same assistant. No model API, no token count,
no wall-clock, not reproducible.

## What it can show

1. The rubric is applicable: every artifact got a score and a flag without an argument about the scale.
2. The two conditions are separable at all (pilot: fit 3.0 [2–4] → 5.0 [3–5]; out-of-scene 3/6 → 0/6).
3. Where the mapping step probably does not pay (the refusal, and the LED analogy) — both predicted
   before writing, which is the only honest use of a self-fulfilling pilot.

## What it cannot show

Any effect size, any cost, anything citable. The author of the artifacts is the author of the scores.

## Files

| file | role |
|---|---|
| `artifacts.json` | the twelve artifacts, with an explicit `honesty` field |
| `blind_sheet.csv` | the neutral, shuffled sheet that was scored |
| `ratings.csv` | the scores, with a per-artifact note |
| `results.md` | the generated tables (also summarised in report §5.2 and the poster's red box) |
| `manifest.json` | what was built, from `src/pilot_build.py` |

## Reproduce the tables

```bash
python src/pilot_build.py                              # expand artifacts.json -> exp/out_pilot/
python src/score.py --dir exp/out_pilot                # -> exp/scores_pilot.csv
python src/report.py --scores exp/scores_pilot.csv \
                     --ratings pilot/ratings.csv \
                     --out pilot/results.md
```

## Retire it

When a real run exists, delete `exp/pilot/`, the pilot box in report §5.2 and the red box in the
poster, and run `report.py` with the real `scores.csv` and `ratings_merged.csv`.
