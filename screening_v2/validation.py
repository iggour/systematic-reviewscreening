"""
Human validation of LLM screening (registered on OSF, update of 8 Dec 2026)
==========================================================================
python validation.py sample [N]   draw N random records (default 350, fixed seed) and write two blinded
                                  reviewer sheets: output/validation/reviewer_1.csv, reviewer_2.csv
python validation.py agree        after both sheets are filled (and consensus.csv if needed):
                                  reviewer-reviewer and LLM-consensus agreement -> output/validation/agreement.json

Reviewers fill column `decision` with include / exclude / uncertain (same meaning as the LLM prompt),
optionally `exclusion_code`, without seeing each other's sheet or the LLM output.
Disagreements are listed in disagreements.csv; resolve them in consensus.csv (columns id, decision).
"""

import csv
import json
import random
import sys
from pathlib import Path

BASE = Path(__file__).parent
OUT = BASE / "output"
VDIR = OUT / "validation"
SEED = 20261208
FWD = {"include", "uncertain"}          # sent forward to full text


def read(p):
    with open(p, encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def sample(n=350):
    VDIR.mkdir(parents=True, exist_ok=True)
    recs = read(OUT / "records_dedup.csv")
    rng = random.Random(SEED)
    pick = rng.sample(recs, min(n, len(recs)))
    cols = ["id", "title", "abstract", "year", "decision", "exclusion_code", "notes"]
    for k in (1, 2):
        rows = list(pick)
        random.Random(SEED + k).shuffle(rows)            # different order for each reviewer
        with open(VDIR / f"reviewer_{k}.csv", "w", newline="", encoding="utf-8-sig") as f:
            w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore")
            w.writeheader()
            for r in rows:
                w.writerow({**r, "decision": "", "exclusion_code": "", "notes": ""})
    print(f"{len(pick)} records -> {VDIR}/reviewer_1.csv, reviewer_2.csv (seed {SEED})")


def kappa(a, b, labels):
    n = len(a)
    po = sum(x == y for x, y in zip(a, b)) / n
    pe = sum((a.count(l) / n) * (b.count(l) / n) for l in labels)
    return (po - pe) / (1 - pe) if pe < 1 else 1.0


def kappa_ci(a, b, labels, reps=2000):
    rng = random.Random(SEED)
    idx = range(len(a))
    ks = []
    for _ in range(reps):
        s = [rng.choice(idx) for _ in idx]
        ks.append(kappa([a[i] for i in s], [b[i] for i in s], labels))
    ks.sort()
    return round(kappa(a, b, labels), 3), round(ks[int(0.025 * reps)], 3), round(ks[int(0.975 * reps)], 3)


def agree():
    r1 = {r["id"]: r["decision"].strip().lower() for r in read(VDIR / "reviewer_1.csv")}
    r2 = {r["id"]: r["decision"].strip().lower() for r in read(VDIR / "reviewer_2.csv")}
    ids = [i for i in r1 if r1[i] and r2.get(i)]
    if len(ids) < len(r1):
        print(f"warning: {len(r1) - len(ids)} records not yet decided by both reviewers")
    labels3 = ["include", "uncertain", "exclude"]
    a3, b3 = [r1[i] for i in ids], [r2[i] for i in ids]
    a2, b2 = [x in FWD for x in a3], [x in FWD for x in b3]

    cons_file = VDIR / "consensus.csv"
    cons = {}
    if cons_file.exists():   # accepts a 'decision' or 'consensus' column (e.g. a filled copy of disagreements.csv)
        for r in read(cons_file):
            v = (r.get("decision") or r.get("consensus") or "").strip().lower()
            if v in ("include", "uncertain", "exclude"):
                cons[r["id"]] = v
    dis = [i for i in ids if (r1[i] in FWD) != (r2[i] in FWD)]
    if dis:
        recs = {r["id"]: r for r in read(VDIR / "reviewer_1.csv")}
        with open(VDIR / "disagreements.csv", "w", newline="", encoding="utf-8-sig") as f:
            w = csv.writer(f)
            w.writerow(["id", "title", "reviewer_1", "reviewer_2", "consensus"])
            for i in dis:
                w.writerow([i, recs[i]["title"], r1[i], r2[i], cons.get(i, "")])
    unresolved = [i for i in dis if i not in cons]
    final = {i: (cons[i] if i in cons else r1[i]) for i in ids}   # agreed (forward/exclude) or consensus

    res = {
        "n_double_screened": len(ids),
        "reviewer_vs_reviewer": {
            "kappa_3class_95CI": kappa_ci(a3, b3, labels3),
            "kappa_forward_vs_exclude_95CI": kappa_ci(a2, b2, [True, False]),
            "percent_agreement_forward_vs_exclude": round(sum(x == y for x, y in zip(a2, b2)) / len(ids), 3),
            "disagreements": len(dis), "unresolved": len(unresolved),
        },
    }
    llm_file = OUT / "screening_llm.csv"
    if llm_file.exists() and not unresolved:
        llm = {r["id"]: r["decision"] for r in read(llm_file)}
        ids_l = [i for i in ids if llm.get(i) in ("include", "exclude", "uncertain")]
        h = [final[i] in FWD for i in ids_l]
        m = [llm[i] in FWD for i in ids_l]
        tp = sum(x and y for x, y in zip(h, m)); fn = sum(x and not y for x, y in zip(h, m))
        tn = sum(not x and not y for x, y in zip(h, m)); fp = sum(not x and y for x, y in zip(h, m))
        missed = [i for i, x, y in zip(ids_l, h, m) if x and not y]
        res["llm_vs_human_consensus"] = {
            "n": len(ids_l),
            "kappa_forward_vs_exclude_95CI": kappa_ci(h, m, [True, False]),
            "sensitivity": round(tp / (tp + fn), 3) if tp + fn else None,
            "specificity": round(tn / (tn + fp), 3) if tn + fp else None,
            "TP_FN_TN_FP": [tp, fn, tn, fp],
            "missed_by_llm_ids": missed,
        }
    elif unresolved:
        print(f"{len(unresolved)} disagreements unresolved: fill consensus.csv (see disagreements.csv), then rerun")
    (VDIR / "agreement.json").write_text(json.dumps(res, indent=2))
    print(json.dumps(res, indent=2))


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "sample":
        sample(int(sys.argv[2]) if len(sys.argv) > 2 else 350)
    elif cmd == "agree":
        agree()
    else:
        print(__doc__)
