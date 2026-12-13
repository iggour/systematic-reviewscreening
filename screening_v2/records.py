"""
Parsing, deduplication and country assignment for PubMed (.nbib), Embase-Ovid (.ris) and IEEE (.ris) exports.
Standard library only.
"""

import re
from pathlib import Path
from country import country_from_affiliation, has_email


# ---------------------------------------------------------------- parsers

def _tagged_lines(path, tag_re):
    """Yield (tag, value) pairs, joining continuation lines (6-space indent)."""
    tag, buf = None, []
    with open(path, encoding="utf-8", errors="replace") as f:
        for raw in f:
            line = raw.rstrip("\n").rstrip("\r")
            m = tag_re.match(line)
            if m:
                if tag:
                    yield tag, " ".join(buf).strip()
                tag, buf = m.group(1).strip(), [m.group(2)]
            elif line.startswith("      ") and tag:
                buf.append(line.strip())
            elif line.strip() == "":
                if tag:
                    yield tag, " ".join(buf).strip()
                tag, buf = None, []
                yield "__BLANK__", ""
        if tag:
            yield tag, " ".join(buf).strip()


def parse_nbib(path):
    recs, cur, author = [], None, None
    for tag, val in _tagged_lines(path, re.compile(r"^([A-Z]{2,4})\s*- ?(.*)$")):
        if tag == "PMID":
            if cur:
                recs.append(cur)
            cur = {"PMID": val, "authors": [], "PT": [], "LA": [], "AID": []}
            author = None
        if cur is None or tag == "__BLANK__":
            continue
        if tag == "FAU":
            author = {"name": val, "aff": []}
            cur["authors"].append(author)
        elif tag == "AD" and author is not None:
            author["aff"].append(val)
        elif tag in ("PT", "LA", "AID"):
            cur[tag].append(val)
        elif tag in ("TI", "AB", "DP", "JT", "LID"):
            cur[tag] = (cur.get(tag, "") + " " + val).strip()
    if cur:
        recs.append(cur)

    out = []
    for r in recs:
        doi = ""
        for s in [r.get("LID", "")] + r["AID"]:
            m = re.search(r"(10\.\S+)\s*\[doi\]", s)
            if m:
                doi = m.group(1)
                break
        # corresponding author: first author whose affiliation carries an e-mail
        corr = next((a for a in r["authors"] if any(has_email(x) for x in a["aff"])), None)
        if corr:
            aff = next(x for x in corr["aff"] if has_email(x))
            src = "pubmed_email_author"
        elif r["authors"] and r["authors"][0]["aff"]:
            aff = r["authors"][0]["aff"][0]
            src = "pubmed_first_author_provisional"
        else:
            aff, src = "", "none"
        out.append({
            "source_db": "pubmed", "pmid": r["PMID"], "doi": doi,
            "title": r.get("TI", ""), "abstract": r.get("AB", ""),
            "year": _year(r.get("DP", "")), "journal": r.get("JT", ""),
            "first_author": r["authors"][0]["name"] if r["authors"] else "",
            "pub_type": "; ".join(r["PT"]), "language": "; ".join(r["LA"]),
            "corr_affiliation": aff, "country_source": src,
        })
    return out


def parse_ris(path):
    recs, cur = [], {}
    for tag, val in _tagged_lines(path, re.compile(r"^([A-Z][A-Z0-9])  - ?(.*)$")):
        if tag == "__BLANK__":
            continue
        if tag == "ER":
            if cur:
                recs.append(cur)
            cur = {}
            continue
        cur.setdefault(tag, []).append(val)
    if cur:
        recs.append(cur)

    out = []
    for r in recs:
        g = lambda *tags: next((" ".join(r[t]) for t in tags if r.get(t)), "")
        db = g("DB").lower()
        source = "ieee" if "ieee" in db else "embase" if ("embase" in db or r.get("AN")) else "other"
        authors = r.get("A1") or r.get("AU") or []
        corr_aff = g("AD")
        if corr_aff:
            src = "embase_correspondence" if source == "embase" else f"{source}_AD"
        elif r.get("M1"):
            corr_aff, src = r["M1"][0], f"{source}_first_affiliation_provisional"
        else:
            src = "none_fulltext_needed" if source == "ieee" else "none"
        if source == "embase" and not country_from_affiliation(corr_aff) and r.get("M1"):
            corr_aff, src = r["M1"][0], "embase_first_affiliation_provisional"
        out.append({
            "source_db": source, "pmid": g("ID") if source == "embase" else "",
            "doi": g("DO").strip(), "title": g("T1", "TI"), "abstract": g("N2", "AB"),
            "year": _year(g("Y1", "PY", "DA")), "journal": g("JF", "T2", "JO"),
            "first_author": authors[0] if authors else "",
            "pub_type": "; ".join(r.get("PT", []) or r.get("TY", [])), "language": g("LA") or "English",
            "corr_affiliation": corr_aff, "country_source": src,
        })
    return out


def _year(s):
    m = re.search(r"(19|20)\d{2}", s or "")
    return m.group(0) if m else ""


def load_inputs(input_dir):
    recs, per_file = [], {}
    for p in sorted(Path(input_dir).iterdir()):
        if p.suffix.lower() == ".nbib":
            r = parse_nbib(p)
        elif p.suffix.lower() == ".ris":
            r = parse_ris(p)
        else:
            continue
        per_file[p.name] = len(r)
        recs.extend(r)
    return recs, per_file


# ---------------------------------------------------------------- deduplication

_SRC_RANK = {"embase_correspondence": 0, "pubmed_email_author": 1,
             "pubmed_first_author_provisional": 2, "embase_first_affiliation_provisional": 3}


def _norm_title(t):
    return re.sub(r"[^a-z0-9]", "", (t or "").lower())


def deduplicate(recs):
    """Union records sharing a DOI, PMID, or normalised title (+ same year)."""
    parent = list(range(len(recs)))

    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    keys = {}
    for i, r in enumerate(recs):
        ks = []
        if r["doi"]:
            ks.append("doi:" + r["doi"].lower().rstrip("."))
        if r["pmid"]:
            ks.append("pmid:" + r["pmid"].strip())
        nt = _norm_title(r["title"])
        if len(nt) > 30:
            ks.append("ti:" + nt + ":" + r["year"])
        for k in ks:
            if k in keys:
                parent[find(i)] = find(keys[k])
            else:
                keys[k] = i

    groups = {}
    for i in range(len(recs)):
        groups.setdefault(find(i), []).append(recs[i])

    merged = []
    for grp in groups.values():
        base = max(grp, key=lambda r: (len(r["abstract"]) > 0, r["source_db"] == "pubmed", len(r["abstract"])))
        m = dict(base)
        m["source_db"] = ";".join(sorted({r["source_db"] for r in grp}))
        for f in ("doi", "pmid", "journal", "year"):
            if not m[f]:
                m[f] = next((r[f] for r in grp if r[f]), "")
        with_c = [r for r in grp if country_from_affiliation(r["corr_affiliation"])] or grp
        best = min(with_c, key=lambda r: _SRC_RANK.get(r["country_source"], 9))
        m["corr_affiliation"], m["country_source"] = best["corr_affiliation"], best["country_source"]
        m["country"] = country_from_affiliation(m["corr_affiliation"])
        merged.append(m)
    return merged, len(recs) - len(merged)
