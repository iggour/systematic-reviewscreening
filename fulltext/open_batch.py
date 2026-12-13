"""Open the next batch of missing papers as Chrome tabs (you download each PDF by hand).

    cd ~/Desktop/"evidence map"/fulltext
    python3 open_batch.py 1 15      # opens rows 1-15 of download_queue.csv (same # as the Excel list)
    python3 open_batch.py next 15   # opens the next 15 rows not yet matched (one tab every 10 s)
    add --direct to open plain DOI links instead of UBC OpenAthens links

Connect to UBC VPN first. Downloads go to ~/Downloads as usual; Claude then matches each PDF
to its record (by DOI/title), copies it to fulltext/manual/<id>.pdf and records it in manual_matched.csv.
"""
import csv, subprocess, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
rows = list(csv.DictReader(open(HERE / "download_queue.csv", encoding="utf-8-sig")))
done = set()
log = HERE / "manual_matched.csv"
if log.exists():
    done = {r["id"] for r in csv.DictReader(open(log, encoding="utf-8-sig"))}

DIRECT = "--direct" in sys.argv
GAP = None
if "--gap" in sys.argv:
    k = sys.argv.index("--gap"); GAP = float(sys.argv[k + 1]); del sys.argv[k:k + 2]
sys.argv = [a for a in sys.argv if a != "--direct"]
if len(sys.argv) >= 2 and sys.argv[1] == "next":
    n = int(sys.argv[2]) if len(sys.argv) > 2 else 15
    batch = [r for r in rows if r["id"] not in done][:n]
else:
    a = int(sys.argv[1]) if len(sys.argv) > 1 else 1
    b = int(sys.argv[2]) if len(sys.argv) > 2 else a + 14
    batch = [r for r in rows if a <= int(r["n"]) <= b]

# UBC licensed access now goes through OpenAthens (not campus IP / VPN). Log in once at
# library.ubc.ca (Login, top right) in Chrome; these redirector links then reuse that session.
# Use --direct to open plain DOI links instead.
OA = "https://go.openathens.net/redirector/ubc.ca?url="
from urllib.parse import quote
urls = [r["link"] if DIRECT else OA + quote(r["link"], safe="") for r in batch if r["link"]]
for r in batch:
    print(f'#{r["n"]:>4}  {r["id"]}  {r["publisher"]:<9} {r["title"][:80]}')
# Open tabs one at a time with a pause: many tabs hitting the same publisher at once
# triggers rate limiting (IEEE answers HTTP 420). Change with --gap SECONDS.
import time
gap = GAP if GAP is not None else 10.0
for i, u in enumerate(urls):
    subprocess.run(["open", "-a", "Google Chrome", u])
    print(f"  opened {i + 1}/{len(urls)}", flush=True)
    if i < len(urls) - 1:
        time.sleep(gap)
print(f"opened {len(urls)} tabs")
