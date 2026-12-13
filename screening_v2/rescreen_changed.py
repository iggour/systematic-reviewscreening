"""Drop LLM decisions for records whose abstract changed after re-running `screen.py prepare`
(used once, 9 Dec 2026, after IEEE abstracts were re-exported in full).
Old files are kept in output/round1_truncated_ieee/. Run `screen.py screen` afterwards."""
import csv
OLD = "output/round1_truncated_ieee/records_dedup.csv"
NEW = "output/records_dedup.csv"
LLM = "output/screening_llm.csv"
read = lambda p: list(csv.DictReader(open(p, encoding="utf-8-sig")))
old = {r["id"]: r["abstract"] for r in read(OLD)}
new = {r["id"]: r["abstract"] for r in read(NEW)}
changed = {i for i in new if old.get(i) != new[i]}
print(f"records: old {len(old)}, new {len(new)}; ids only in new {len(set(new)-set(old))}, only in old {len(set(old)-set(new))}; abstract changed {len(changed)}")
rows = read(LLM)
keep = [r for r in rows if r["id"] in new and r["id"] not in changed]
with open(LLM, "w", newline="", encoding="utf-8-sig") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(keep)
print(f"screening_llm.csv: {len(rows)} -> {len(keep)} rows kept; {len(new)-len(keep)} to (re)screen")
