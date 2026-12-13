"""
Screening pipeline v2 (registered on OSF, update of 8 Dec 2026)
================================================================
Step 1  python screen.py prepare   parse input/*.nbib|*.ris, deduplicate, assign country (rule-based)
Step 2  python screen.py screen    LLM title/abstract screening (DeepSeek or Gemini, fixed prompt), resumable
Step 3  python validation.py ...   human dual-screening validation sample and agreement statistics

Outputs (output/):
  records_dedup.csv          one row per unique record, with source databases and country
  prisma_counts.json         records per file, duplicates removed, language exclusions
  screening_llm.csv          LLM decision, exclusion code, category, etc. per record
Standard library only. Requires config.py (see config_example.py).
"""

import csv
import os
import hashlib
import json
import re
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

from records import load_inputs, deduplicate
from screening_prompt import SYSTEM_PROMPT, FEW_SHOT, OUTPUT_KEYS, PROMPT_VERSION

BASE = Path(__file__).parent
IN_DIR, OUT_DIR = BASE / "input", BASE / "output"
DEDUP_CSV = OUT_DIR / "records_dedup.csv"
LLM_CSV = OUT_DIR / "screening_llm.csv"

REC_FIELDS = ["id", "source_db", "pmid", "doi", "title", "abstract", "year", "journal", "first_author",
              "pub_type", "language", "country", "country_source", "corr_affiliation"]
LLM_FIELDS = (["id", "source_db", "title", "year", "doi"] + OUTPUT_KEYS +
              ["cache_hit_tokens", "cache_miss_tokens", "output_tokens", "pre_screen", "model", "prompt_version", "timestamp"])


def rec_id(r):
    key = (r["doi"] or r["pmid"] or re.sub(r"[^a-z0-9]", "", r["title"].lower())).lower()
    return hashlib.md5(key.encode()).hexdigest()[:12]


def is_english(lang):
    return bool(re.search(r"\beng", lang or "", re.I))


# ---------------------------------------------------------------- step 1

def prepare():
    OUT_DIR.mkdir(exist_ok=True)
    recs, per_file = load_inputs(IN_DIR)
    if not recs:
        sys.exit("input/ has no .nbib or .ris files")
    merged, dups = deduplicate(recs)
    for r in merged:
        r["id"] = rec_id(r)
    with open(DEDUP_CSV, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=REC_FIELDS, extrasaction="ignore")
        w.writeheader()
        w.writerows(merged)
    counts = {
        "records_per_file": per_file, "records_total": len(recs), "duplicates_removed": dups,
        "unique_records": len(merged),
        "non_english": sum(1 for r in merged if not is_english(r["language"])),
        "country_assigned": sum(1 for r in merged if r["country"]),
        "country_source": {k: sum(1 for r in merged if r["country_source"] == k)
                           for k in sorted({r["country_source"] for r in merged})},
    }
    (OUT_DIR / "prisma_counts.json").write_text(json.dumps(counts, indent=2, ensure_ascii=False))
    print(json.dumps(counts, indent=2, ensure_ascii=False))


# ---------------------------------------------------------------- step 2

def _post(url, payload, headers, timeout=120):
    req = urllib.request.Request(url, data=json.dumps(payload).encode(),
                                 headers={"Content-Type": "application/json", **headers}, method="POST")
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read())


def _request(cfg, title, abstract):
    """One LLM call. Returns (parsed_json_text, usage_dict)."""
    user = f"Title: {title}\nAbstract: {abstract or '[no abstract available]'}"
    if cfg.PROVIDER == "deepseek":
        msgs = [{"role": "system", "content": SYSTEM_PROMPT}]
        msgs += [{"role": "assistant" if m["role"] == "model" else "user", "content": m["content"]} for m in FEW_SHOT]
        msgs.append({"role": "user", "content": user})
        res = _post("https://api.deepseek.com/chat/completions",
                    {"model": cfg.MODEL_NAME, "messages": msgs, "temperature": 0, "max_tokens": 400,
                     "thinking": {"type": "disabled"}, "response_format": {"type": "json_object"}},
                    {"Authorization": f"Bearer {cfg.API_KEY}"})
        u = res.get("usage", {})
        return res["choices"][0]["message"]["content"], {
            "cache_hit_tokens": u.get("prompt_cache_hit_tokens", 0),
            "cache_miss_tokens": u.get("prompt_cache_miss_tokens", u.get("prompt_tokens", 0)),
            "output_tokens": u.get("completion_tokens", 0)}
    # gemini
    msgs = list(FEW_SHOT) + [{"role": "user", "content": user}]
    res = _post(f"https://generativelanguage.googleapis.com/v1beta/models/{cfg.MODEL_NAME}:generateContent?key={cfg.API_KEY}",
                {"contents": [{"role": m["role"], "parts": [{"text": m["content"]}]} for m in msgs],
                 "systemInstruction": {"parts": [{"text": SYSTEM_PROMPT}]},
                 "generationConfig": {"temperature": 0, "responseMimeType": "application/json"}}, {})
    u = res.get("usageMetadata", {})
    return res["candidates"][0]["content"]["parts"][0]["text"], {
        "cache_hit_tokens": u.get("cachedContentTokenCount", 0),
        "cache_miss_tokens": u.get("promptTokenCount", 0) - u.get("cachedContentTokenCount", 0),
        "output_tokens": u.get("candidatesTokenCount", 0)}


def call_llm(cfg, title, abstract, retries=5):
    for attempt in range(retries):
        try:
            txt, usage = _request(cfg, title, abstract)
            out = json.loads(re.sub(r"^```(json)?|```$", "", txt.strip()))
            if out.get("decision") not in ("include", "exclude", "uncertain"):
                raise ValueError(f"bad decision: {out.get('decision')}")
            out.update(usage)
            return out
        except urllib.error.HTTPError as e:
            if e.code in (401, 402, 403):
                raise SystemExit(f"HTTP {e.code}: check API key / account balance. {e.read()[:200]!r}")
            if e.code == 429 or e.code >= 500:
                time.sleep(min(60, 5 * 2 ** attempt))
            else:
                return {"decision": "error", "reason": f"HTTP {e.code}: {e.read()[:200]!r}"}
        except SystemExit:
            raise
        except Exception as e:  # timeouts, JSON/format errors: retry
            if attempt == retries - 1:
                return {"decision": "error", "reason": str(e)[:200]}
            time.sleep(3)
    return {"decision": "error", "reason": "max retries"}


def deepseek_peak(t=None):
    """DeepSeek peak hours: 01:00-04:00 and 06:00-10:00 UTC, Monday-Friday."""
    t = t or time.gmtime()
    return t.tm_wday < 5 and (1 <= t.tm_hour < 4 or 6 <= t.tm_hour < 10)


def wait_offpeak():
    if deepseek_peak():
        print(f"[{time.strftime('%H:%M')}] DeepSeek peak hours: pausing until off-peak ...", flush=True)
        while deepseek_peak():
            time.sleep(60)
        print(f"[{time.strftime('%H:%M')}] off-peak again, resuming", flush=True)


USAGE = ["cache_hit_tokens", "cache_miss_tokens", "output_tokens"]


def screen():
    from concurrent.futures import ThreadPoolExecutor, as_completed
    import config as cfg
    cfg.PROVIDER = getattr(cfg, "PROVIDER", "gemini")
    env = "DEEPSEEK_API_KEY" if cfg.PROVIDER == "deepseek" else "GEMINI_API_KEY"
    cfg.API_KEY = os.environ.get(env) or getattr(cfg, env, "")
    if not cfg.API_KEY or cfg.API_KEY.startswith("YOUR_"):
        sys.exit(f"Set {env} (environment variable or config.py)")
    if not cfg.API_KEY.isascii() or " " in cfg.API_KEY.strip():
        sys.exit(f"{env} contains non-ASCII characters or spaces - paste the real key (sk-...), not a placeholder")
    workers = getattr(cfg, "WORKERS", 1)
    offpeak = cfg.PROVIDER == "deepseek" and getattr(cfg, "OFFPEAK_ONLY", True)

    with open(DEDUP_CSV, encoding="utf-8-sig") as f:
        recs = list(csv.DictReader(f))
    done = set()
    if LLM_CSV.exists():
        with open(LLM_CSV, encoding="utf-8-sig") as f:
            done = {r["id"] for r in csv.DictReader(f) if r["decision"] != "error"}
    todo = [r for r in recs if r["id"] not in done]
    if "--test" in sys.argv:
        todo = todo[: int(sys.argv[sys.argv.index("--test") + 1]) if len(sys.argv) > sys.argv.index("--test") + 1 else 5]
    elif getattr(cfg, "TEST_MODE", False):
        todo = todo[: cfg.TEST_COUNT]
    print(f"{len(recs)} records, {len(done)} already screened, {len(todo)} to go | "
          f"{cfg.PROVIDER}/{cfg.MODEL_NAME} | prompt {PROMPT_VERSION} | workers {workers} | off-peak only {offpeak}")

    def job(r):
        if not is_english(r["language"]):
            return r, {"decision": "exclude", "exclusion_code": "E7_NOT_ENGLISH",
                       "reason": f"language: {r['language']}"}, "language"
        if offpeak:
            wait_offpeak()
        if cfg.PROVIDER != "deepseek":
            time.sleep(60.0 / cfg.REQUESTS_PER_MINUTE)
        return r, call_llm(cfg, r["title"], r["abstract"]), ""

    new_file = not LLM_CSV.exists()
    tot = dict.fromkeys(USAGE, 0)
    counts = {}
    with open(LLM_CSV, "a", newline="", encoding="utf-8-sig") as f, ThreadPoolExecutor(workers) as ex:
        w = csv.DictWriter(f, fieldnames=LLM_FIELDS, extrasaction="ignore")
        if new_file:
            w.writeheader()
        futs = [ex.submit(job, r) for r in todo]
        for i, fut in enumerate(as_completed(futs), 1):
            r, out, pre = fut.result()
            row = {k: r[k] for k in ("id", "source_db", "title", "year", "doi")}
            row.update({k: out.get(k) for k in OUTPUT_KEYS + USAGE})
            row.update(pre_screen=pre, model=f"{cfg.PROVIDER}/{cfg.MODEL_NAME}", prompt_version=PROMPT_VERSION,
                       timestamp=time.strftime("%Y-%m-%dT%H:%M:%S"))
            w.writerow(row)
            f.flush()
            for k in USAGE:
                tot[k] += int(out.get(k) or 0)
            d = out.get("decision")
            counts[d] = counts.get(d, 0) + 1
            if i % 25 == 0 or i == len(todo) or d == "error":
                cost = (tot["cache_hit_tokens"] * 0.003 + tot["cache_miss_tokens"] * 0.15 + tot["output_tokens"] * 0.6) / 1e6
                print(f"[{i}/{len(todo)}] {counts} | tokens hit/miss/out {tot['cache_hit_tokens']}/"
                      f"{tot['cache_miss_tokens']}/{tot['output_tokens']} | ~${cost:.3f} at off-peak deepseek-flash rates", flush=True)
    print(f"done -> {LLM_CSV}. Rows with decision=error are retried on the next run.")


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "prepare":
        prepare()
    elif cmd == "screen":
        screen()
    else:
        print(__doc__)
