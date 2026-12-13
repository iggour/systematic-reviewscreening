"""Collect every retrieved full text and convert it to plain text: text/<id>.txt + fulltext_sources.csv.

Sources, in order of preference for each record:
  manual/<id>.pdf      (downloaded by hand)
  tdm/<id>.pdf         (Wiley TDM API)
  epmc/<id>.xml        (Europe PMC JATS XML)
  Zotero PDF           (path from zotero_pdf_status.csv, relative to the Zotero data folder)
Needs pdftotext (poppler).   python3 extract_text.py <zotero_data_dir>
"""
import csv, html, re, subprocess, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ZOT = Path(sys.argv[1]).expanduser() if len(sys.argv) > 1 else Path("~/Zotero").expanduser()
OUT = HERE / "text"; OUT.mkdir(exist_ok=True)
cand = list(csv.DictReader(open(HERE / "fulltext_retrieval_status.csv", encoding="utf-8-sig")))
zot = {r["id"]: r["pdf_path"] for r in csv.DictReader(open(HERE / "zotero_pdf_status.csv", encoding="utf-8-sig")) if r["pdf_path"]}


def pdf_text(p):
    r = subprocess.run(["pdftotext", str(p), "-"], capture_output=True, text=True, timeout=180)
    pages = r.stdout.count("\f") + 1
    return r.stdout, pages


def xml_text(p):
    x = p.read_text("utf-8", "ignore")
    x = re.sub(r"<(xref|ext-link)[^>]*>.*?</\1>", " ", x, flags=re.S)
    x = re.sub(r"</(p|title|sec|tr|caption|label|th|td)>", "\n", x)
    x = re.sub(r"<[^>]+>", " ", x)
    x = html.unescape(re.sub(r"[ \t]+", " ", x))
    return x, ""


rows = []
for r in cand:
    i = r["id"]
    src = None
    for kind, p in (("manual", HERE / "manual" / f"{i}.pdf"), ("wiley_tdm", HERE / "tdm" / f"{i}.pdf"),
                    ("europepmc", HERE / "epmc" / f"{i}.xml"), ("zotero", ZOT / zot[i] if i in zot else None)):
        if p is not None and p.exists():
            src = (kind, p); break
    if not src:
        rows.append([i, "", "", 0, "", "no_fulltext"]); continue
    kind, p = src
    out = OUT / f"{i}.txt"
    try:
        if out.exists() and out.stat().st_size > 0:
            t = out.read_text("utf-8", "ignore"); pages = ""
        else:
            t, pages = xml_text(p) if p.suffix == ".xml" else pdf_text(p)
            out.write_text(t, "utf-8")
        status = "ok" if len(t.strip()) > 3000 else "too_little_text"   # e.g. scanned PDF or landing page
        rows.append([i, kind, str(p), len(t), pages, status])
    except Exception as e:
        rows.append([i, kind, str(p), 0, "", f"error:{type(e).__name__}"])

with open(HERE / "fulltext_sources.csv", "w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f); w.writerow(["id", "source", "path", "chars", "pages", "status"]); w.writerows(rows)
from collections import Counter
print(Counter(r[5] for r in rows), Counter(r[1] for r in rows))
