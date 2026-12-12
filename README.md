# nlp-lecture-games

**Live at https://github.com/DDW626/nlp-lecture-games**

Code, data and audit for the final project **"One lecture, eleven games: dramatising a textbook unit
without rewriting it"** — Track C, **brief C11** (adapted to a full unit with the instructor's
approval), CSC5051/CSC6052/MDS5110, CUHK-Shenzhen, Fall 2026.

## The one-paragraph version

Brief C11 asks for a 60–90 second skit that teaches four to six words through context. We stretched
the idea to a whole lecture: a five-chapter serial with **158 subtitle lines**, **eleven playable
levels** (seven distinct mechanics) and twelve NLP concepts woven in. The script is authored and
**frozen**, so teaching can only enter through three kinds of gap the author left behind — which turns
"where does this concept go" into a table with a right answer. Twelve concepts were proposed, **ten
were built**, and **two were refused**. An audit of the delivered build reports **158/158** lines
traceable with **0** violations and a funnel of **12 → 10 → 11 pages → 7 playable**.

## Reproduce the headline numbers (30 seconds)

```bash
python evidence/audit_study0.py        # Tables 4 and 5 of the report  -> evidence/study0.json
python exp/src/verify_mapping.py       # 5 verbatim anchors / 1 refusal / 0 missing
python exp/src/gen_pack.py --check-prompts   # the two conditions differ only in the mapping block
python exp/src/run.py --dry-run        # the 24 jobs of the (unrun) comparison grid
```

Everything above is standard-library Python 3.9+ and needs no network.

## Status of the comparison

| what | status |
|---|---|
| audit of the shipped build (Tables 4–5) | **real**, recomputed by `evidence/audit_study0.py` |
| the mapping comparison (Table 6) | **empty by design** — filled by `exp/src/report.py` after a model run and two human rating sheets |
| the pilot (±§5.2, `exp/pilot/`) | **simulated**: 12 modules written *and* scored by one AI assistant. Shows the instrument separates the conditions; estimates nothing |
| transfer quiz | **released, not administered** — no learning claim is made |

## Repository layout

```
evidence/        audit_study0.py + study0.json (every audit number)
exp/
  frozen_heldout.json   the six held-out concepts, frozen before generation
  mapping_rows.json     condition-B rows; every anchor machine-checked against the source
  beats.json            the 18 beats both conditions see
  prompts/cond_A.md     mechanical slot assignment
  prompts/cond_B.md     human-authored source-mapping row
  src/                  beats, gen_pack, run, score, blind, report, verify_mapping, pilot_build
  pilot/                PILOT ONLY: 12 artifacts written and scored by one AI assistant
  quiz/quiz.md          the 10-item transfer quiz - released, never administered
poster/         poster.pdf (A0) and its figures
report/         report.pdf (A4) and its sources
product/        3d-anchor.html - the core fragment (bonus artifact)
docs/           generation standard (14 rules) and the AI-use statement
data/           anchor_table.csv - the 12-row table, with the two refusals marked
push.ps1        creates the repo and pushes it, using your own git identity
```

## What is *not* in this repository

- The course lecture PDF. Request it from the course staff.
- The full manuscript. The six condition-B anchor sentences are quoted in
  `exp/mapping_rows.json` because condition B needs them; the manuscript itself is not redistributed.
- The portrait source images. Only processed WebP cut-outs ship with the product, and
  `docs/ai_use.md` records which model produced each.

## Licences

Code: MIT (`LICENSE`). Text, artwork and music: CC BY 4.0, attributed to the author.

## Citation

```
@misc{c11lecturegames2026,
  title  = {One lecture, eleven games: dramatising a textbook unit without rewriting it},
  author = {WU, Yunfei},
  year   = {2026},
  note   = {CSC5051/CSC6052/MDS5110 final project, brief C11, CUHK-Shenzhen, student 26040297}
}
```
