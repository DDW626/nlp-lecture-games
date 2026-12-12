# Frozen run configuration

Fill this in **before** the first real generation and do not change it afterwards. The report must
quote these values verbatim.

| field | value |
|---|---|
| model id | `<fill in>` |
| provider | `openai` / `anthropic` |
| API date | `<2026-12-__>` |
| temperature | 0.7 |
| max_tokens | 1600 |
| retry budget | 1 per artifact |
| seeds | 17, 42 |
| artifacts | 6 items × 2 conditions × 2 seeds = 24 |
| prompt hashes | run `python src/gen_pack.py --check-prompts` and paste the printed `shared-part sha256[:16]` |
| frozen held-out | 2026-12-12 (see `frozen_heldout.json`) |

## Recorded runs

| date | provider | model | artifacts | structural failures | notes |
|---|---|---|---:|---:|---|
| 2026-12-12 | `stub` | deterministic template | 24 | 0 | harness validation only — artifacts carry a `STUB` badge and live in `out_stub/`; **never analysed** |
| 2026-12-12 | `assistant-pilot` | AI assistant (Copilot in VS Code) | 12 | 0 | **PILOT, not a run**: artifacts written and scored by the same assistant, one seed, no cost. Fenced off in report §5.3; see `pilot/README.md` |
| | | | | | |
