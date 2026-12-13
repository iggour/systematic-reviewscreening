"""Fetch missing full texts through publishers' official text-and-data-mining (TDM) APIs.

  Elsevier : Article Retrieval API, full-text XML   (env ELSEVIER_API_KEY)
  Wiley    : TDM API, PDF                           (env WILEY_TDM_TOKEN)

Run on the UBC network (campus Wi-Fi or UBC VPN): access depends on UBC's subscriptions.
Keys are read from environment variables only and are never written to disk.

    cd ~/Desktop/"evidence map"/fulltext
    export ELSEVIER_API_KEY=...
    export WILEY_TDM_TOKEN=...            # optional; Wiley is skipped without it
    python3 fetch_tdm.py --test 3         # 3 records per publisher first
    python3 fetch_tdm.py                  # all; resumable

Output: tdm/<id>.xml or tdm/<id>.pdf, and tdm_log.csv (one row per attempt).
Standard library only.
"""
import csv, os, sys, time, urllib.parse, urllib.request, urllib.error
from pathlib import Path

HERE = Path(__file__).resolve().parent
MISSING = HERE / "fulltext_missing.csv"
OUTDIR = HERE / "tdm"
LOG = HERE / "tdm_log.csv"
UA = "evidence-map-scoping-review/1.0 (non-commercial TDM; UBC)"

ELS = os.environ.get("ELSEVIER_API_KEY", "").strip()
WIL = os.environ.get("WILEY_TDM_TOKEN", "").strip()
for name, v in (("ELSEVIER_API_KEY", ELS), ("WILEY_TDM_TOKEN", WIL)):
    if v and (not v.isascii() or " " in v):
        sys.exit(f"{name} contains non-ASCII characters or spaces - paste the real key, not a placeholder")


def get(url, headers):
    req = urllib.request.Request(url, headers={"User-Agent": UA, **headers})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return r.status, r.headers.get("Content-Type", ""), r.read()
    except urllib.error.HTTPError as e:
        return e.code, e.headers.get("Content-Type", "") if e.headers else "", e.read()[:2000]
    except Exception as e:
        return -1, "", str(e).encode()[:500]


def fetch_elsevier(doi):
    url = "https://api.elsevier.com/content/article/doi/" + urllib.parse.quote(doi, safe="/") + "?view=FULL"
    code, ctype, body = get(url, {"X-ELS-APIKey": ELS, "Accept": "text/xml"})
    if code != 200:
        return f"http_{code}", None, ".xml"
    txt = body.decode("utf-8", "ignore")
    # full text is present only when the article body (ce:sections / originalText) is returned
    if "<ce:sections" in txt or ("<originalText" in txt and len(txt) > 20000):
        return "ok_fulltext", body, ".xml"
    return "abstract_only", body, ".xml"


def fetch_wiley(doi):
    url = "https://api.wiley.com/onlinelibrary/tdm/v1/articles/" + urllib.parse.quote(doi, safe="")
    code, ctype, body = get(url, {"Wiley-TDM-Client-Token": WIL})
    if code == 200 and body[:4] == b"%PDF":
        return "ok_fulltext", body, ".pdf"
    return f"http_{code}", None, ".pdf"


PUBS = {"Elsevier": (fetch_elsevier, ELS, 1.0), "Wiley": (fetch_wiley, WIL, 10.5)}  # seconds between calls


def debug(doi):
    """Print what Elsevier returns for one DOI (status + start of the body), with and without view=FULL."""
    for q in ("?view=FULL", ""):
        url = "https://api.elsevier.com/content/article/doi/" + urllib.parse.quote(doi, safe="/") + q
        code, ctype, body = get(url, {"X-ELS-APIKey": ELS, "Accept": "text/xml"})
        print(f"--- {q or '(default view)'}: HTTP {code} {ctype}\n{body[:700].decode('utf-8','ignore')}\n")
    url = "https://api.elsevier.com/content/article/entitlement/doi/" + urllib.parse.quote(doi, safe="/")
    code, ctype, body = get(url, {"X-ELS-APIKey": ELS, "Accept": "application/json"})
    print(f"--- entitlement check: HTTP {code}\n{body[:700].decode('utf-8','ignore')}\n")
    oa = "10.1016/j.biopsych.2015.10.017"   # an Elsevier article Zotero found as open access
    url = "https://api.elsevier.com/content/article/doi/" + urllib.parse.quote(oa, safe="/")
    code, ctype, body = get(url, {"X-ELS-APIKey": ELS, "Accept": "text/xml"})
    print(f"--- open-access test ({oa}): HTTP {code}, {len(body)} bytes\n{body[:300].decode('utf-8','ignore')}")


def main():
    if "--debug" in sys.argv:
        return debug(sys.argv[sys.argv.index("--debug") + 1])
    test = int(sys.argv[sys.argv.index("--test") + 1]) if "--test" in sys.argv else None
    OUTDIR.mkdir(exist_ok=True)
    done = set()
    if LOG.exists():
        with open(LOG, encoding="utf-8-sig") as f:
            done = {(r["id"], r["publisher"]) for r in csv.DictReader(f) if r["status"] in ("ok_fulltext", "abstract_only")}
    rows = list(csv.DictReader(open(MISSING, encoding="utf-8-sig")))
    new_log = not LOG.exists()
    with open(LOG, "a", newline="", encoding="utf-8-sig") as lf:
        w = csv.writer(lf)
        if new_log:
            w.writerow(["id", "publisher", "doi", "status", "file", "time"])
        for pub, (fn, key, pause) in PUBS.items():
            todo = [r for r in rows if r["publisher"] == pub and r["doi"] and (r["id"], pub) not in done]
            if not key:
                print(f"{pub}: no key set - skipped ({len(todo)} records)")
                continue
            if test:
                todo = todo[:test]
            print(f"{pub}: {len(todo)} to fetch (~{len(todo) * pause / 60:.0f} min)")
            stats = {}
            for i, r in enumerate(todo, 1):
                status, body, ext = fn(r["doi"])
                path = ""
                if body is not None:
                    path = f"tdm/{r['id']}{'' if status == 'ok_fulltext' else '_abstract'}{ext}"
                    (HERE / path).write_bytes(body)
                w.writerow([r["id"], pub, r["doi"], status, path, time.strftime("%Y-%m-%d %H:%M:%S")]); lf.flush()
                stats[status] = stats.get(status, 0) + 1
                if status in ("http_401", "http_403") and stats[status] >= 5 and not stats.get("ok_fulltext"):
                    print(f"  stopping {pub}: repeated {status} - check the key and that you are on the UBC network/VPN")
                    break
                if i % 10 == 0 or i == len(todo):
                    print(f"  [{i}/{len(todo)}] {stats}")
                time.sleep(pause)
    print("done ->", LOG)


if __name__ == "__main__":
    main()
