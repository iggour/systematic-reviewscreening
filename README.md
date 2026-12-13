# systematic-reviewscreening

Code, prompts and derived data for the scoping review / evidence map
**"AI in Quantitative Neuroimaging of Paediatric Developmental Brain Disorders, 2015–2025"**
(OSF registration: https://osf.io/sxqn6). Version 2 (December 2026) is a full re-run after peer review.

## Workflow (v2)

| Step | Folder | What happens | Result |
|---|---|---|---|
| 1. Search | `search_v3/` | PubMed, Embase (Ovid), IEEE Xplore; full strategies and log | 5,247 records |
| 2. Deduplication | `screening_v2/records.py` | DOI/PMID/title matching | 3,811 unique |
| 3. Title/abstract screening | `screening_v2/screen.py`, `screening_prompt.py`, `SCREENING_GUIDE.md` | LLM (DeepSeek) screens every record; uncertain records go forward | 1,592 to full text |
| 4. Validation of step 3 | `screening_v2/validation.py` | 350 records double-screened by two humans; consensus as reference | reviewers κ 0.68; LLM vs consensus κ 0.89, sensitivity 98.5%, specificity 92.6% |
| 5. Full-text retrieval | `fulltext/fetch_tdm.py`, `open_batch.py`, `auto_download.py`, `match_downloads.py` | publisher TDM APIs, Europe PMC, Zotero, library access | 1,522 assessed, 70 not retrieved |
| 6. Full-text screening + extraction | `fulltext/ft_prompt.py` (prompt ft-v2.1), `ft_screen.py`, `FULLTEXT_CODEBOOK.md` | LLM decides eligibility and extracts data items with verbatim evidence quotes; 20-paper pilot vs independent human (19/20, κ 0.89) | `fulltext/ft_llm.jsonl` |
| 7. Human verification | `fulltext/verification/` | every LLM unclear and include decision checked by a human; data items checked field by field on a random 20% of includes; all LLM excludes re-checked | `verification_summary.md` |
| 8. Final data | `fulltext/final/merge_final.py` | merges LLM output, human decisions and corrections (`manual_overrides.csv`), normalises vocabularies | `included_studies.csv` (1,081), `fulltext_decisions_all.csv`, `prisma_fulltext_counts.json` |
| 9. Figures | `r-scripts/` | PRISMA 2020 flow diagram and ggplot2 figures from `included_studies.csv`; `tools/preview_figures.py` makes quick previews without R | `figures/` |

Run figures from the repository root: `Rscript r-scripts/run_all.R`.

## Key rules
- Paediatric (C3): all <18 y, a separately analysed <18 y subgroup, or mean/median <18 y, from ages the paper reports.
  If a paper reports no ages but uses a whole public dataset (ABIDE, ADHD-200, ABCD, HBN/WiDS, dHCP, PNC), the dataset's
  documented ages are used (`age_criterion = dataset`); these studies are removed in a sensitivity analysis.
- Publication year: 2015–2025 by issue year; records with a later issue year are excluded (E8).
- Target conditions: NDD, NDD outcome, congenital brain malformations (CBM), inborn errors of metabolism (IEM).
- Verification level of each included study is in the `verification` column (`pilot_independent`, `full_field`, `decision_only`).

## Not in this repository
Full texts and their extracted text (copyright), raw database exports (licence), API keys (`config.py`, environment
variables), and the human reviewers' working sheets with personal notes. `legacy_v1/` holds the first-submission code.

## Licence
See `LICENSE`.
