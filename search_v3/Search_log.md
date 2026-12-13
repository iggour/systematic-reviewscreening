# Search log (v3)

## PubMed (MEDLINE)
- Interface: PubMed via NCBI E-utilities (same index as pubmed.ncbi.nlm.nih.gov); query strings exactly as in Search_strategies_v3.md §二
- Date run: 2026-12-08 (19:17 UTC)

| Line | Description | Hits |
|---|---|---|
| #1 | AI / ML | 766,014 |
| #2 | Imaging | 2,669,442 |
| #3 | Population (paediatric incl. fetal) | 5,907,554 |
| #4 | Epilepsy / cerebral palsy | 343,410 |
| #5 | Disorders also occurring in adults (require #3) | 159,036 |
| #6 | Core developmental brain disorders (NDD + CBM + IEM) | 647,370 |
| #7 | #1 AND #2 AND ((#3 AND (#4 OR #5)) OR #6) | 2,934 |
| #8 | #7 AND 2015/01/01–2025/12/31 [dp] | 2,158 |
| #9 | #8 NOT reviews / editorials / letters / comments / errata / retractions / protocols | 1,896 |
| #10 | #9 NOT (animals NOT humans) | 1,882 |
| #11 | #10 NOT EEG/MEG-only studies | **1,783** |

- Exported: 1,783 records, MEDLINE format incl. AD (affiliation) fields → `pubmed_v3_20261208_n1783.nbib`
- Recall check: 514 of the 700 previously included studies indexed in PubMed are retrieved; the rest were checked by title and are mostly out of scope under the revised criteria (normative development, psychiatric, adult)
- Superseded: `pubmed_v2_20261208_n4058.nbib` (v2 strategy, 4,058 records) — 不再使用
- Previous version (v1, original manuscript): 165 records

## Embase (Ovid)
- Interface: Ovid, Embase 1974 to 2026 December 04, via UBC Library EZproxy; strategy as in Search_strategies_v3.md §三
- Date run: 2026-12-08

| Line | Description | Hits |
|---|---|---|
| #1 | AI / ML Emtree | 959,948 |
| #2 | AI / ML free text | 790,233 |
| #3 | #1 OR #2 | 1,163,818 |
| #4 | Imaging | 3,902,865 |
| #5 | Population (paediatric incl. fetal) | 6,563,849 |
| #6 | Epilepsy / cerebral palsy | 592,949 |
| #7 | Disorders also occurring in adults (require #5) | 233,887 |
| #8 | Core developmental brain disorders | 724,741 |
| #9 | #3 AND #4 AND ((#5 AND (#6 OR #7)) OR #8) | 5,420 |
| #10 | limit to 2015–2025 | 3,992 |
| #11 | limit to article / article in press / conference paper | 2,656 |
| #12 | NOT (animal NOT human) | 2,615 |
| #13 | EEG/MEG-only titles | 67,792 |
| #14 | #12 NOT #13 | **2,475** |

- Exported: 2,475 records, RIS, Complete Reference (abstract present in 2,460; author affiliation AD in 2,244) → `embase_ovid_v3_20261208_n2475.ris`
- Previous version (v1, original manuscript): 1,977 records

## PubMed + Embase overlap (by DOI)
- PubMed DOIs 1,773; Embase DOIs 2,465; overlap 1,292; union ≈ 2,946（正式去重在筛选脚本里做，另按标题匹配）

文件位置：桌面 `evidence map/search_v3/`

## IEEE Xplore
- Interface: ieeexplore.ieee.org Command Search (All Metadata); strategy as in Search_strategies_v3.md §四
- Date run: 2026-12-08 (20:15 UTC; first attempt at 19:40 UTC failed — IEEE Xplore outage, HTTP 502)
- Filters: Publication year 2015–2025; Content type = Conferences, Journals, Early Access Articles

| Sub-search | Description | Hits |
|---|---|---|
| IEEE-1 | AI × imaging × paediatric × (epilepsy/CP/adult-occurring disorders) | 71 |
| IEEE-2 | AI × imaging × NDD terms | 875 |
| IEEE-3 | AI × imaging × CBM terms | 58 |
| IEEE-4 | AI × imaging × IEM terms | 2 |
| Combined, deduplicated by article number | | **989** |

- Exported: 989 records (title, authors, venue, year, DOI, abstract) → `ieee_v3_20261208_n989.ris`
- Note: IEEE's CSV export with author affiliations requires a personal IEEE account; affiliations for IEEE records are therefore not in the export and will be taken from the full text at the full-text stage.

## Three-database overlap (by DOI, before formal deduplication)
- PubMed 1,773 / Embase 2,465 / IEEE 987 DOIs; IEEE∩Embase 112; IEEE∩PubMed 113; union ≈ 3,804

## IEEE Xplore — abstract re-export (9 Dec 2026, 04:01 UTC)
- Problem: the 8 Dec export (`ieee_v3_20261208_n989.ris`) carried IEEE's search-result abstracts, truncated to ~400 characters ("..."); found during validation (73 of 350 sample records affected).
- Fix: same 989 article numbers re-exported with IEEE Xplore's citation export, format RIS, "Citation and Abstract" → `ieee_v3_20261209_n989_raw_citation_abstract.ris` (989 records, 989 abstracts).
- Merged into the original records (all other fields unchanged; 987 matched by DOI, 2 by title; HTML entities decoded) → `ieee_v3_20261209_n989_fullabstract.ris`; no abstract still truncated (abstract length 223–2,878 characters, median 1,358).
- The search itself was not re-run; record set unchanged (989).
