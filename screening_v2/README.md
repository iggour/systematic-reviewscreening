# systematic-reviewscreening — v2 (revision, 8 Dec 2026)

LLM-assisted title/abstract screening for the scoping review
"AI in quantitative neuroimaging of paediatric developmental brain disorders (2015–2025)".
Protocol: OSF registration (update of 8 Dec 2026). Standard-library Python only (3.9+).

## What changed from v1
| | v1 | v2 |
|---|---|---|
| Eligible conditions in prompt | NDD only, incl. epilepsy and cerebral palsy | NDD (+ outcome subgroup), CBM, IEM; FCD/MCD/TSC → CBM; epilepsy only with CBM/IEM cause; CP excluded |
| Age | ≤18, assumed from diagnosis if not stated | criteria (a)–(c); not stated → `uncertain` (checked at full text) |
| Studies without a target disorder | not addressed | excluded (code E4E) |
| EEG | listed as modality | EEG/MEG alone excluded; CT, ultrasound, fNIRS, MRS added |
| Exclusion reasons | free text | fixed codes (E1–E7) for the PRISMA flow diagram |
| Country | guessed by LLM from abstract (69% missing) | rule-based from the corresponding author's affiliation field (`country.py`) |
| Data extraction | LLM from abstract in the same call | removed from screening; extraction is done from full text |
| LLM self-reported confidence | reported | removed (not a calibrated quantity) |
| Deduplication | DOI or title, first record kept | DOI / PMID / title+year linked; source databases kept for PRISMA |
| Source detection bug | IEEE and Embase RIS could be mislabelled | fixed (uses DB field) |
| Reproducibility | temperature 0.1 | temperature 0, thinking off; model, prompt version and token usage written on every row |
| LLM | Gemini 2.0 Flash, sequential | DeepSeek (`deepseek-flash`) or Gemini; parallel, off-peak guard |
| Validation | single-reviewer spot checks | `validation.py`: random 350-record dual human screening, κ with bootstrap 95% CI, LLM sensitivity/specificity |

## Run
```bash
cp config_example.py config.py          # PROVIDER='deepseek', MODEL_NAME='deepseek-flash'
export DEEPSEEK_API_KEY=sk-...          # or put the key in config.py
python3 screen.py prepare               # -> output/records_dedup.csv, output/prisma_counts.json
python3 validation.py sample 350        # -> output/validation/reviewer_1.csv, reviewer_2.csv
python3 screen.py screen --test 5       # dry run on 5 records
caffeinate -i python3 screen.py screen  # full run (macOS: keeps the Mac awake); resumable, rerun retries errors
python3 validation.py agree             # after both reviewers have filled their sheets
```
DeepSeek: requests run in parallel (`WORKERS`); with `OFFPEAK_ONLY = True` the script pauses during peak hours
(01:00–04:00 and 06:00–10:00 UTC, Mon–Fri). Token usage is written per record; the running cost is printed.
Records with decision `include` or `uncertain` go to human full-text review.

## Files
- `screen.py` — prepare / screen
- `screening_prompt.py` — frozen prompt, few-shot examples, output keys (`PROMPT_VERSION`)
- `records.py` — parsers for PubMed .nbib, Embase-Ovid .ris, IEEE .ris; deduplication
- `country.py` — rule-based country from affiliation
- `validation.py` — human validation sample and agreement statistics
- `SCREENING_GUIDE.md` — instructions for human reviewers
