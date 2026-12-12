# -*- coding: utf-8 -*-
"""Fill a prompt template, call a model, validate the JSON, render a single-file HTML artifact.

    python src/gen_pack.py --check-prompts         # cond_A and cond_B must differ only in [MAPPING]
    python src/gen_pack.py --demo                  # render one stub artifact to stdout paths
    python src/gen_pack.py --cond B --id H2 --seed 17 --provider openai

Providers
--------
stub       deterministic template, no network. Used to validate the harness end to end.
           Every stub artifact is stamped STUB and lives in exp/out_stub/.
openai     any OpenAI-compatible /chat/completions endpoint (set OPENAI_API_KEY, OPENAI_BASE_URL optional).
anthropic  Anthropic messages API (set ANTHROPIC_API_KEY).
"""
import argparse
import hashlib
import json
import os
import re
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import (BEATS, EXP, FROZEN, MAPPING, OUT, OUT_STUB, PROMPTS,  # noqa: E402
                    read_json, read_text, write_json)

# Fixed generation budget. Do not change between conditions.
TEMPERATURE = 0.7
MAX_TOKENS = 1600
RETRIES = 1


# --------------------------------------------------------------------------- prompts
def prompt_block(path):
    """Return the text outside the [MAPPING] block, plus the block itself."""
    text = read_text(path)
    m = re.search(r"\*\*Where the module goes.*?\*\*Task\.\*\*", text, re.S)
    if not m:
        raise SystemExit("cannot find the [MAPPING] block in %s" % path)
    return text[:m.start()], text[m.start():m.end()], text[m.end():]


def check_prompts():
    a = prompt_block(os.path.join(PROMPTS, "cond_A.md"))
    b = prompt_block(os.path.join(PROMPTS, "cond_B.md"))
    ok = True
    for name, i in (("head", 0), ("tail", 2)):
        if a[i] != b[i]:
            ok = False
            print("MISMATCH outside [MAPPING]: %s of cond_A vs cond_B" % name)
    same = hashlib.sha256((a[0] + a[2]).encode("utf-8")).hexdigest()[:16]
    print("shared-part sha256[:16] = %s" % same)
    return ok


def beats_text():
    data = read_json(BEATS)
    return "\n".join("[%02d] %s" % (b["index"], b["summary"]) for b in data["beats"])


def fill(cond, item, mapping_row, assigned_beat):
    head, block, tail = prompt_block(os.path.join(PROMPTS, "cond_%s.md" % cond))
    slots = {
        "{{title_en}}": item["title_en"],
        "{{title_zh}}": item["title_zh"],
        "{{definition}}": item.get("definition", item["title_en"]),
        "{{layer}}": item.get("layer", "Lecture 2"),
        "{{beats}}": beats_text(),
    }
    if cond == "A":
        slots["{{assigned_beat_index}}"] = str(assigned_beat)
    else:
        slots["{{anchor_sentence}}"] = mapping_row["anchor_sentence"]
        slots["{{artifact_form}}"] = mapping_row["artifact_form"]
        slots["{{teaching_exit}}"] = mapping_row["teaching_exit"]
    text = head + block + tail
    for k, v in slots.items():
        text = text.replace(k, v)
    left = re.findall(r"\{\{[a-z_]+\}\}", text)
    if left:
        raise SystemExit("unfilled slots: %s" % ", ".join(sorted(set(left))))
    return text


# --------------------------------------------------------------------------- providers
def call_stub(prompt, item, cond):
    """Deterministic stand-in so the harness can be exercised without a model."""
    tag = "STUB"
    return json.dumps({
        "beat_index": 0,
        "anchor_quote": "NONE",
        "bridge_lines": ["[%s] knowledge point: %s" % (tag, item["title_en"]),
                         "[%s] condition %s, no model call was made" % (tag, cond)],
        "question": "这是占位题：%s 属于哪一层？" % item["title_zh"],
        "options": ["占位选项 A", "占位选项 B", "占位选项 C"],
        "answer_index": 0,
        "reveal_on_wrong": "占位揭晓（stub）。",
        "repair_line": "又修复了一点破损的核心。"
    }, ensure_ascii=False)


def call_openai(prompt, seed):
    import urllib.request
    key = os.environ.get("OPENAI_API_KEY")
    if not key:
        raise SystemExit("OPENAI_API_KEY is not set")
    base = os.environ.get("OPENAI_BASE_URL", "https://api.openai.com/v1")
    model = os.environ.get("C15_MODEL", "gpt-4o-mini")
    body = json.dumps({
        "model": model, "temperature": TEMPERATURE, "max_tokens": MAX_TOKENS, "seed": seed,
        "messages": [{"role": "user", "content": prompt}],
    }).encode("utf-8")
    req = urllib.request.Request(base.rstrip("/") + "/chat/completions", data=body,
                                 headers={"Content-Type": "application/json",
                                          "Authorization": "Bearer " + key})
    with urllib.request.urlopen(req, timeout=180) as r:
        data = json.loads(r.read().decode("utf-8"))
    return data["choices"][0]["message"]["content"], data.get("usage", {}), model


def call_anthropic(prompt, seed):
    import urllib.request
    key = os.environ.get("ANTHROPIC_API_KEY")
    if not key:
        raise SystemExit("ANTHROPIC_API_KEY is not set")
    model = os.environ.get("C15_MODEL", "claude-sonnet-4-5")
    body = json.dumps({
        "model": model, "max_tokens": MAX_TOKENS, "temperature": TEMPERATURE,
        "messages": [{"role": "user", "content": prompt}],
    }).encode("utf-8")
    req = urllib.request.Request("https://api.anthropic.com/v1/messages", data=body,
                                 headers={"Content-Type": "application/json",
                                          "x-api-key": key, "anthropic-version": "2023-06-01"})
    with urllib.request.urlopen(req, timeout=180) as r:
        data = json.loads(r.read().decode("utf-8"))
    text = "".join(b.get("text", "") for b in data.get("content", []))
    return text, data.get("usage", {}), model


# --------------------------------------------------------------------------- validation
def extract_json(text):
    m = re.search(r"\{.*\}", text, re.S)
    if not m:
        raise ValueError("no JSON object in response")
    return json.loads(m.group(0))


def validate(obj):
    errs = []
    if not isinstance(obj.get("bridge_lines"), list) or not (1 <= len(obj["bridge_lines"]) <= 9):
        errs.append("bridge_lines must have 1-9 entries")
    if not isinstance(obj.get("options"), list) or len(obj["options"]) != 3:
        errs.append("options must have exactly 3 entries")
    if obj.get("answer_index") not in (0, 1, 2):
        errs.append("answer_index must be 0, 1 or 2")
    if not str(obj.get("anchor_quote", "")).strip():
        errs.append("anchor_quote missing")
    return errs


# --------------------------------------------------------------------------- render
HTML = u"""<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8">
<title>%(title)s</title>
<style>
html,body{margin:0;height:100%%;background:#05080b;color:#dfe8ec;
  font-family:"Microsoft YaHei","PingFang SC",system-ui,sans-serif}
#stage{position:absolute;inset:0;display:flex;flex-direction:column;
  align-items:center;justify-content:center;padding:6vh 8vw;box-sizing:border-box}
.tag{font-size:13px;letter-spacing:.18em;color:#4a6b78;margin-bottom:14px}
h1{font-size:34px;font-weight:500;margin:0 0 8px;letter-spacing:.04em}
.sub{font-size:14px;color:#8fa6b2;margin-bottom:26px}
.lines{max-width:900px;font-size:19px;line-height:1.9;color:#dfe8ec}
.lines p{margin:.2em 0}
.q{margin-top:26px;font-size:18px;color:#eafcff}
.opts{display:flex;gap:14px;margin-top:16px;flex-wrap:wrap;justify-content:center}
.opt{cursor:pointer;border:1px solid #24363f;background:rgba(255,255,255,.02);
  padding:12px 22px;border-radius:3px;font-size:16px;min-width:180px;text-align:center}
.opt:hover{border-color:#2fd08a}
.opt.wrong{border-color:#e8616a;color:#e8616a}
.opt.right{border-color:#2fd08a;color:#2fd08a}
#reveal{margin-top:18px;font-size:15px;color:#8fa6b2;min-height:1.4em;text-align:center;max-width:760px}
#repair{margin-top:30px;font-size:17px;color:#2fd08a;letter-spacing:.06em}
.badge{position:fixed;top:14px;right:18px;font-size:12px;letter-spacing:.14em;color:#e2c14a}
.stub{border:1px solid #e2c14a;padding:4px 10px}
.pct{position:fixed;left:18px;bottom:14px;font:12px "Courier New",monospace;color:#4a6b78}
</style></head><body>
%(badge)s
<div id="stage">
  <div class="tag">%(layer)s ／ %(concept)s</div>
  <h1>%(title)s</h1>
  <div class="sub">%(meta)s</div>
  <div class="lines">%(lines)s</div>
  <div class="q">%(question)s</div>
  <div class="opts">%(options)s</div>
  <div id="reveal"></div>
  <div id="repair">%(repair)s</div>
</div>
<div class="pct">%(pid)s</div>
<script>
var A=%(answer)d,R=%(reveal)s;
Array.prototype.forEach.call(document.querySelectorAll('.opt'),function(el,i){
  el.addEventListener('click',function(){
    if(i===A){el.className='opt right';document.getElementById('reveal').textContent='';}
    else{el.className='opt wrong';document.getElementById('reveal').textContent=R;}
  });
});
</script></body></html>
"""


def render(obj, item, meta, pid, stub=False):
    lines = "".join("<p>%s</p>" % escape(x) for x in obj["bridge_lines"])
    opts = "".join('<div class="opt">%s</div>' % escape(o) for o in obj["options"])
    badge = '<div class="badge stub">STUB · NOT EXPERIMENTAL DATA</div>' if stub else ""
    return HTML % {
        "title": escape(item["title_zh"]),
        "concept": escape(item.get("layer", "Lecture 2")),
        "layer": escape(item.get("layer", "NLP")),
        "meta": escape(meta),
        "lines": lines,
        "question": escape(obj["question"]),
        "options": opts,
        "answer": int(obj["answer_index"]),
        "reveal": json.dumps(obj["reveal_on_wrong"], ensure_ascii=False),
        "repair": escape(obj["repair_line"]),
        "badge": badge,
        "pid": escape(pid),
    }


def escape(s):
    return (str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;"))


# --------------------------------------------------------------------------- main
def assigned_beats(n_items):
    """Condition A: lecture order, evenly spread over the 18 beats."""
    n_beats = read_json(BEATS)["n"]
    step = n_beats / float(n_items)
    return [int(i * step) for i in range(n_items)]


def run_one(cond, item, seed, provider, assigned_beat=None):
    mapping_row = read_json(MAPPING)["rows"].get(item["id"], {})
    prompt = fill(cond, item, mapping_row, assigned_beat)
    t0 = time.time()
    usage = {}
    model = "stub"
    if provider == "stub":
        raw = call_stub(prompt, item, cond)
    elif provider == "openai":
        raw, usage, model = call_openai(prompt, seed)
    elif provider == "anthropic":
        raw, usage, model = call_anthropic(prompt, seed)
    else:
        raise SystemExit("unknown provider %s" % provider)
    elapsed = time.time() - t0

    attempts = 0
    obj, errs = None, ["no attempt"]
    while attempts <= RETRIES:
        try:
            obj = extract_json(raw)
            errs = validate(obj)
            if not errs:
                break
        except Exception as e:  # noqa: BLE001
            errs = [str(e)]
        attempts += 1
        if provider == "stub":
            break

    record = {
        "schema": "artifact/1",
        "condition": cond,
        "item": item["id"],
        "seed": seed,
        "provider": provider,
        "model": model,
        "temperature": TEMPERATURE,
        "max_tokens": MAX_TOKENS,
        "retries_used": attempts,
        "seconds": round(elapsed, 2),
        "usage": usage,
        "prompt_sha256": hashlib.sha256(prompt.encode("utf-8")).hexdigest(),
        "prompt": prompt,
        "raw_response": raw,
        "artifact": obj,
        "validation_errors": errs,
    }
    return record


def write_artifact(record, item, dest, stub):
    pid = "%s_%s_s%d" % (record["condition"], record["item"], record["seed"])
    meta = "cond %s · seed %d · %s" % (record["condition"], record["seed"], record["model"])
    html = render(record["artifact"], item, meta, pid, stub=stub)
    path = os.path.join(dest, pid + ".html")
    os.makedirs(dest, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(html)
    json_path = os.path.join(dest, pid + ".json")
    write_json(json_path, record)
    return path, json_path


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check-prompts", action="store_true")
    ap.add_argument("--demo", action="store_true")
    ap.add_argument("--cond", choices=["A", "B"])
    ap.add_argument("--id")
    ap.add_argument("--seed", type=int, default=17)
    ap.add_argument("--provider", default="stub", choices=["stub", "openai", "anthropic"])
    a = ap.parse_args()

    if a.check_prompts:
        sys.exit(0 if check_prompts() else 1)

    frozen = read_json(FROZEN)["items"]
    items = {i["id"]: i for i in frozen}
    ab = assigned_beats(len(frozen))

    if a.demo:
        item = frozen[0]
        rec = run_one("A", item, 17, "stub", ab[0])
        p, j = write_artifact(rec, item, OUT_STUB, stub=True)
        print("wrote", p)
        print("wrote", j)
        return

    if not (a.cond and a.id):
        raise SystemExit("use --demo, --check-prompts, or --cond X --id Hn")
    idx = [i["id"] for i in frozen].index(a.id)
    rec = run_one(a.cond, items[a.id], a.seed, a.provider, ab[idx])
    dest = OUT_STUB if a.provider == "stub" else OUT
    p, j = write_artifact(rec, items[a.id], dest, stub=(a.provider == "stub"))
    print(json.dumps({k: rec[k] for k in ("condition", "item", "seed", "provider", "model",
                                          "seconds", "retries_used", "validation_errors")},
                     ensure_ascii=False))
    print("wrote", p)


if __name__ == "__main__":
    main()
