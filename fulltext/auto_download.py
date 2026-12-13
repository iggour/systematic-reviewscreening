"""Walk through the missing papers one at a time: open a tab, wait for you to download the PDF, file it, open the next.

    cd ~/Desktop/"evidence map"/fulltext
    python3 auto_download.py            # all remaining records, in Excel-list order
    python3 auto_download.py IEEE       # only one publisher
    python3 auto_download.py --skip Elsevier --skip IEEE   # everything except these
Stop any time with Ctrl+C; run again to continue where you left off.

For each record it opens the paper (through UBC OpenAthens) and waits:
  - you download the PDF  -> it is copied to manual/<id>.pdf and the next tab opens
  - you press Enter        -> marked "no access", next tab opens
  - you type s + Enter     -> skipped for now (asked again next run)
  - nothing for 3 minutes  -> skipped for now
At least --gap seconds (default 15) pass between two tabs, to stay under publisher rate limits.
Log: manual_download_log.csv. Claude later checks each PDF's DOI/title against its record.
Log in once at library.ubc.ca (Login, top right) in Chrome before starting.
"""
import csv, select, shutil, subprocess, sys, time
from pathlib import Path
from urllib.parse import quote

HERE = Path(__file__).resolve().parent
DL = Path("~/Downloads").expanduser()
MANUAL = HERE / "manual"; MANUAL.mkdir(exist_ok=True)
LOG = HERE / "manual_download_log.csv"
OA = "https://go.openathens.net/redirector/ubc.ca?url="
args = sys.argv[1:]
gap = 15.0
if "--gap" in args:
    k = args.index("--gap"); gap = float(args[k + 1]); del args[k:k + 2]
skip = set()
while "--skip" in args:
    k = args.index("--skip"); skip.add(args[k + 1].lower()); del args[k:k + 2]
pub = args[0] if args else None

rows = list(csv.DictReader(open(HERE / "download_queue.csv", encoding="utf-8-sig")))
last = {}
if LOG.exists():
    for r in csv.DictReader(open(LOG, encoding="utf-8-sig")):
        last[r["id"]] = r["status"]          # the latest entry per record wins
settled = {i for i, s in last.items() if s in ("downloaded", "no_access")}
settled |= {p.stem.split("_")[0] for p in MANUAL.glob("*.pdf")}
settled -= {i for i, s in last.items() if s == "misfiled_redo"}
todo = [r for r in rows if r["id"] not in settled and r["link"] and (pub is None or r["publisher"].lower() == pub.lower())
        and r["publisher"].lower() not in skip]
print(f"{len(todo)} records to go" + (f" ({pub})" if pub else ""))

new_log = not LOG.exists()
lf = open(LOG, "a", newline="", encoding="utf-8-sig"); w = csv.writer(lf)
if new_log:
    w.writerow(["id", "n", "publisher", "status", "file", "time"])


def pdfs():
    return {p: p.stat().st_mtime for p in DL.glob("*.pdf")}


last_open = 0.0
saved_sizes = {p.stat().st_size for p in MANUAL.glob("*.pdf")}   # a re-downloaded copy of an earlier paper has the same size
try:
    for i, r in enumerate(todo, 1):
        wait = gap - (time.time() - last_open)
        if wait > 0:
            time.sleep(wait)
        # let any download still in progress (e.g. a second click on the previous paper) finish first
        while list(DL.glob("*.crdownload")):
            time.sleep(1)
        time.sleep(2)
        before = pdfs()
        t0 = time.time()
        subprocess.run(["open", "-a", "Google Chrome", OA + quote(r["link"], safe="")])
        last_open = time.time()
        print(f"\n[{i}/{len(todo)}] #{r['n']} {r['publisher']} {r['ta']}  {r['title'][:90]}")
        print("   download the PDF  |  Enter = no access  |  s + Enter = skip", flush=True)
        status, fname = "skipped", ""
        while time.time() - t0 < 180:
            new = [p for p, m in pdfs().items() if p not in before or m > before[p]]
            new = [p for p in new if not p.name.endswith(".crdownload") and p.stat().st_size > 10_000
                   and p.stat().st_size not in saved_sizes]
            if new:
                time.sleep(2)  # let the download finish writing
                p = max(new, key=lambda q: q.stat().st_mtime)
                shutil.copy2(p, MANUAL / f"{r['id']}.pdf")
                saved_sizes.add(p.stat().st_size)
                status, fname = "downloaded", p.name
                print(f"   saved -> manual/{r['id']}.pdf")
                break
            if select.select([sys.stdin], [], [], 1.0)[0]:
                line = sys.stdin.readline().strip().lower()
                status = "skipped" if line == "s" else "no_access"
                print(f"   {status}")
                break
        else:
            print("   no download in 3 min - skipped for now")
        w.writerow([r["id"], r["n"], r["publisher"], status, fname, time.strftime("%Y-%m-%d %H:%M")]); lf.flush()
except KeyboardInterrupt:
    print("\nstopped - run again to continue")
finally:
    lf.close()
