"""LLM-assisted full-text screening + data extraction (DeepSeek), resumable.

    cd ~/Desktop/"evidence map"/fulltext
    export DEEPSEEK_API_KEY=sk-...
    python3 ft_screen.py --ids pilot_ids.txt      # pilot (20 records)
    python3 ft_screen.py --test 3                 # first 3 records
    python3 ft_screen.py                          # all records with full text
Reads text/<id>.txt (made by extract_text.py); writes ft_llm.jsonl (one JSON line per record).
Runs only in DeepSeek off-peak hours unless --anytime is given.
"""
import json, os, re, sys, time, urllib.error, urllib.request
import csv
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from ft_prompt import SYSTEM_PROMPT, OUTPUT_KEYS, PROMPT_VERSION, dataset_is_paediatric

HERE = Path(__file__).resolve().parent
OUT = HERE / "ft_llm.jsonl"
MODEL = "deepseek-flash"
MAX_CHARS = 90_000          # ~22k tokens of text per paper
WORKERS = 8
KEY = os.environ.get("DEEPSEEK_API_KEY", "").strip()
if not KEY or not KEY.isascii() or " " in KEY:
    sys.exit("Set DEEPSEEK_API_KEY to the real key (sk-..., no Chinese characters or spaces)")


def peak(t=None):
    t = t or time.gmtime()
    return t.tm_wday < 5 and (1 <= t.tm_hour < 4 or 6 <= t.tm_hour < 10)


def prepare_text(t, title):
    t = re.sub(r"[ \t]{2,}", " ", t)
    t = re.sub(r"\n{3,}", "\n\n", t)
    if len(t) > 300_000:                      # whole proceedings volume: keep the chapter
        key = " ".join(re.sub(r"[^a-z0-9 ]", " ", title.lower()).split()[:6])
        flat = re.sub(r"[^a-z0-9 ]", " ", t.lower())
        flat = re.sub(r" +", " ", flat)
        pos = flat.find(key)
        if pos >= 0:
            ratio = pos / max(1, len(flat))
            start = int(ratio * len(t))
            t = t[max(0, start - 2000): start + 120_000]
    m = None
    for m in re.finditer(r"\n\s*(References|REFERENCES|Bibliography|Literature Cited)\s*\n", t):
        pass
    if m and m.start() > 0.4 * len(t):        # drop the reference list
        t = t[: m.start()]
    return t[:MAX_CHARS]


def call(user):
    payload = {"model": MODEL, "temperature": 0, "max_tokens": 1500,
               "thinking": {"type": "disabled"}, "response_format": {"type": "json_object"},
               "messages": [{"role": "system", "content": SYSTEM_PROMPT}, {"role": "user", "content": user}]}
    req = urllib.request.Request("https://api.deepseek.com/chat/completions", data=json.dumps(payload).encode(),
                                 headers={"Content-Type": "application/json", "Authorization": f"Bearer {KEY}"})
    with urllib.request.urlopen(req, timeout=300) as r:
        res = json.loads(r.read())
    u = res.get("usage", {})
    return res["choices"][0]["message"]["content"], (u.get("prompt_cache_hit_tokens", 0),
                                                     u.get("prompt_cache_miss_tokens", u.get("prompt_tokens", 0)),
                                                     u.get("completion_tokens", 0))


def screen_one(rec):
    t = (HERE / "text" / f"{rec['id']}.txt").read_text("utf-8", "ignore")
    body = prepare_text(t, rec["title"])
    user = f"Record id: {rec['id']}\nTitle: {rec['title']}\nYear: {rec['year']}\n\nFULL TEXT:\n{body}"
    for attempt in range(5):
        try:
            txt, usage = call(user)
            out = json.loads(re.sub(r"^```(json)?|```$", "", txt.strip()))
            if out.get("decision") not in ("include", "exclude", "unclear"):
                raise ValueError("bad decision")
            out = {k: out.get(k) for k in OUTPUT_KEYS}
            # deterministic safeguards: an include must rest on a reported paediatric age
            # include needs (i) a reported paediatric age, or (ii) a whole public dataset documented as paediatric
            ac = out.get("age_criterion")
            ok_age = (ac in ("a", "b", "c") and bool(out.get("evidence_age"))) or \
                (ac == "dataset" and dataset_is_paediatric(out.get("datasets")))
            if out["decision"] == "include" and not ok_age:
                out["decision"] = "unclear"
                out["reason"] = "[auto: include without paediatric age evidence -> unclear] " + (out.get("reason") or "")
            out.update(id=rec["id"], chars_sent=len(body), chars_full=len(t), model=MODEL, prompt_version=PROMPT_VERSION,
                       cache_hit=usage[0], cache_miss=usage[1], out_tokens=usage[2], time=time.strftime("%Y-%m-%d %H:%M"))
            return out
        except urllib.error.HTTPError as e:
            if e.code in (401, 402, 403):
                raise SystemExit(f"HTTP {e.code}: check API key / balance")
            time.sleep(min(60, 5 * 2 ** attempt))
        except SystemExit:
            raise
        except urllib.error.URLError as e:
            if "SSL" in str(e) or "CERTIFICATE" in str(e).upper():
                raise SystemExit(f"Cannot open a secure connection to api.deepseek.com ({e.reason}). "
                                 "A network filter (e.g. Cisco Umbrella / VPN / campus firewall) is probably blocking it.")
            if attempt == 4:
                return {"id": rec["id"], "decision": "error", "reason": str(e)[:200], "time": time.strftime("%Y-%m-%d %H:%M")}
            time.sleep(5)
        except Exception as e:
            if attempt == 4:
                return {"id": rec["id"], "decision": "error", "reason": str(e)[:200], "time": time.strftime("%Y-%m-%d %H:%M")}
            time.sleep(3)


def main():
    args = sys.argv[1:]
    src = {r["id"]: r for r in csv.DictReader(open(HERE / "fulltext_sources.csv", encoding="utf-8-sig")) if r["status"] == "ok"}
    meta = {r["id"]: r for r in csv.DictReader(open(HERE / "fulltext_retrieval_status.csv", encoding="utf-8-sig"))}
    ids = [i for i in meta if i in src]
    if "--ids" in args:
        want = [l.strip() for l in open(args[args.index("--ids") + 1]) if l.strip()]
        ids = [i for i in want if i in src]
    done = set()
    if OUT.exists():
        done = {json.loads(l)["id"] for l in open(OUT) if l.strip() and json.loads(l).get("decision") != "error"
                and json.loads(l).get("prompt_version") == PROMPT_VERSION}   # a new prompt version re-screens
    todo = [meta[i] for i in ids if i not in done]
    if "--test" in args:
        todo = todo[: int(args[args.index("--test") + 1])]
    print(f"{len(todo)} to screen | prompt {PROMPT_VERSION} | model {MODEL}")
    anytime = "--anytime" in args
    tot = [0, 0, 0]

    def job(r):
        if not anytime:
            while peak():
                time.sleep(60)
        return screen_one(r)

    with open(OUT, "a") as f, ThreadPoolExecutor(WORKERS) as ex:
        for k, res in enumerate(ex.map(job, todo), 1):
            f.write(json.dumps(res, ensure_ascii=False) + "\n"); f.flush()
            for j, key in enumerate(("cache_hit", "cache_miss", "out_tokens")):
                tot[j] += res.get(key) or 0
            cost = (tot[0] * 0.003 + tot[1] * 0.15 + tot[2] * 0.6) / 1e6
            if k % 10 == 0 or k == len(todo):
                print(f"[{k}/{len(todo)}] last: {res['id']} {res['decision']} | ~${cost:.2f} (off-peak rates)", flush=True)
    print("done ->", OUT)


if __name__ == "__main__":
    main()
