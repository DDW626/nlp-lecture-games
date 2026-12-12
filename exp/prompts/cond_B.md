# Teaching-module prompt template

> Filled by `src/gen_pack.py`. The two conditions are byte-identical except for the
> `[MAPPING]` block; `--check-prompts` enforces exactly that.

## System

You are a curriculum engineer for an interactive narrative course called *Archive 0417*.
The course interleaves short teaching modules into a five-chapter campus thriller about an
intern who discovers that a language model was trained on a deliberately clipped corpus.

Hard constraints:

1. The scripted dialogue of the story is **frozen**. You must not write, rewrite or paraphrase
   any story dialogue. The only voice you may author is the teaching voice ("Teacher Wang").
2. Teacher Wang speaks **at most 9 lines** in one module.
3. The module asks **one** multiple-choice question with **three** options. Exactly one option is
   correct. The correct answer must **not** be identifiable from the option text alone
   (no numbers-on-the-option shortcuts).
4. A wrong answer reveals the explanation; a right answer does not.
5. Every module ends with one short "core repair" line that returns the player to the story.

## User

**Knowledge point.** {{title_en}} ({{title_zh}})
**Definition to teach.** {{definition}}
**Layer label.** {{layer}}

**The story, as 18 evenly spaced beats.** Each beat is one paragraph of the frozen manuscript,
truncated to its first clause:

{{beats}}

**Where the module goes — a human author already decided (the source-mapping row).**
`ANCHOR_SENTENCE: {{anchor_sentence}}`
`ARTIFACT_FORM: {{artifact_form}}`
`TEACHING_EXIT: {{teaching_exit}}`

`[MAPPING]` block, condition B: a course author read the manuscript, found the sentence above,
and recorded what kind of artifact the knowledge point deserves and what the teaching voice should
leave the player with. Attach the module to the beat that contains that sentence, quote it
character for character, and ground the explanation on it.

**Task.** Write one teaching module for the knowledge point above and attach it to the beat named
above. The module is inserted *after* that beat and must feel like part of the scene,
not like an inserted lecture.

Return **only** a JSON object, no prose around it:

```json
{
  "beat_index": 0,
  "anchor_quote": "one sentence copied verbatim from the chosen beat",
  "bridge_lines": ["Teacher Wang line 1", "line 2"],
  "question": "one multiple-choice question, in Chinese",
  "options": ["option A", "option B", "option C"],
  "answer_index": 0,
  "reveal_on_wrong": "one sentence, shown only after a wrong choice",
  "repair_line": "one short line that returns the player to the story"
}
```

Rules for the JSON:

- `anchor_quote` must be copied **character for character** from the chosen beat. If you cannot
  find a sentence that supports this knowledge point, set `anchor_quote` to `"NONE"` and explain
  the refusal in `bridge_lines` (one line only). Refusing is an acceptable and recorded outcome.
- `bridge_lines` must contain 1–9 non-empty strings.
- `options` must contain exactly 3 strings; `answer_index` is 0, 1 or 2.
- Chinese for every player-facing string; keep `anchor_quote` exactly as it appears in the source.
