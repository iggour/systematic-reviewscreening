"""Match PDFs downloaded by hand to records in download_queue.csv and copy them to manual/<id>.pdf.

Looks at every PDF in the given folders (default: ~/Downloads and fulltext/manual), reads the first
two pages with pdftotext, and matches by DOI first, then by title (>= 0.90 similarity).
Originals are left where they are (copy, not move). Results are appended to manual_matched.csv;
PDFs that match nothing are listed in manual_unmatched.csv for a manual look.

    python3 match_downloads.py [folder ...]
Needs pdftotext (poppler).
"""
import csv, difflib, re, shutil, subprocess, sys, time
from pathlib import Path

HERE = Path(__file__).resolve().parent
MANUAL = HERE / "manual"
LOG = HERE / "manual_matched.csv"
UNM = HERE / "manual_unmatched.csv"
MANUAL.mkdir(exist_ok=True)
folders = [Path(p).expanduser() for p in sys.argv[1:]] or [Path("~/Downloads").expanduser(), MANUAL]

rows = list(csv.DictReader(open(HERE / "download_queue.csv", encoding="utf-8-sig")))
norm = lambda s: " ".join(re.sub(r"[^a-z0-9 ]", " ", s.lower()).split())
by_doi = {r["doi"].lower(): r for r in rows if r["doi"]}
titles = [(norm(r["title"]), r) for r in rows]
done = {}
if LOG.exists():
    done = {r["source_file"]: r["id"] for r in csv.DictReader(open(LOG, encoding="utf-8-sig"))}
have = {p.stem.split("_")[0] for p in MANUAL.glob("*.pdf")}


def text_of(p):
    try:
        return subprocess.run(["pdftotext", "-l", "2", str(p), "-"], capture_output=True, text=True, timeout=60).stdout
    except Exception:
        return ""


def match(p, txt):
    stem = p.stem.split("_")[0]
    if any(stem == r["id"] for r in rows):                      # already named by id
        return next(r for r in rows if r["id"] == stem), "filename"
    for d in re.findall(r"10\.\d{4,9}/[^\s\"<>]+", txt):
        d = d.rstrip(".,;)").lower()
        if d in by_doi:
            return by_doi[d], "doi"
    flat = norm(txt[:4000])
    best, score = None, 0.0
    for t, r in titles:
        if len(t) < 20:
            continue
        if t in flat:
            return r, "title_exact"
        s = difflib.SequenceMatcher(None, t, flat[: len(t) + 200]).ratio()
        if s > score:
            best, score = r, s
    return (best, f"title_{score:.2f}") if score >= 0.90 else (None, f"best_{score:.2f}")


new_log = not LOG.exists()
matched, unmatched = 0, []
with open(LOG, "a", newline="", encoding="utf-8-sig") as lf:
    w = csv.writer(lf)
    if new_log:
        w.writerow(["id", "n", "publisher", "method", "source_file", "saved_as", "time"])
    for folder in folders:
        for p in sorted(folder.glob("*.pdf")):
            if str(p) in done or (folder == MANUAL and p.stem.split("_")[0] in have and p.name == f"{p.stem.split('_')[0]}.pdf"):
                continue
            r, how = match(p, text_of(p))
            if not r:
                unmatched.append([str(p), how]); continue
            suffix = "_preprint" if "preprint" in p.stem.lower() else ("_supp" if "supp" in p.stem.lower() else "")
            dest = MANUAL / f"{r['id']}{suffix}.pdf"
            if p.resolve() != dest.resolve():
                shutil.copy2(p, dest)
            w.writerow([r["id"], r["n"], r["publisher"], how, str(p), dest.name, time.strftime("%Y-%m-%d %H:%M")])
            matched += 1
with open(UNM, "w", newline="", encoding="utf-8-sig") as f:
    csv.writer(f).writerows([["file", "note"], *unmatched])
total = len({r["id"] for r in csv.DictReader(open(LOG, encoding="utf-8-sig"))})
print(f"matched this run: {matched} | unmatched PDFs: {len(unmatched)} | records with full text so far: {total}/{len(rows)}")
