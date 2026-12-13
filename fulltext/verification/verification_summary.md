# Full-text human verification – interim summary (2026-12-12)

Source: ft_human_verification.xlsx (sheets 1-4), pilot/ft_pilot_human.xlsx. LLM: DeepSeek, prompt ft-v2.1-2026-12-11.

## Decisions
| Group | n | Human result |
|---|---|---|
| LLM unclear | 185 | 102 include, 83 exclude (E3 75, E5 4, E2 2, E1 1, E4E 1) |
| LLM include, decision check | 810 | 729 confirmed, 81 excluded (E3 63, E4E 7, E1 5, E5 3, E2 3) |
| LLM include, full field check (20%) | 203 | 190 confirmed, 13 excluded |
| LLM exclude, 20% sample | 62 | 51 confirmed, **11 should be included** (7 of them LLM E3) |
| Pilot (independent human) | 20 | 14 include, 3 exclude, **3 unclear (pending)** |

- Precision of LLM include: 919/1013 = 90.7% (95% Wilson CI 88.8-92.4).
- LLM exclude correct: 51/62 = 82.3% (71.0-89.8); false-exclusion rate 17.7% (10.2-29.0) -> all remaining 242 LLM excludes to be checked (ft_human_verification_excludes_rest.xlsx).
- Include decisions overturned by flag: age-by-dataset 37/243 (15.2%), quote not in text 7/51, age from table 9/101, no flag 31/436 (7.1%).

## Field accuracy (190 confirmed includes in the 20% field sample; % correct)
age_criterion 87.9 | modality 88.4 | age_summary 90.5 | n_total 91.1 | n_controls 91.1 | n_cases 92.1 | explainability 92.1 |
validation 93.2 | datasets 94.2 | centres 96.8 | task 97.9 | data_available 97.9 | ai_paradigm 97.9 | algorithms 98.4 |
category 99.5 | country 99.5 | code_available 99.5 | condition 100

## Pending
1. 242 remaining LLM excludes.
2. 3 pilot unclear: a6bd8cc254ec, d9c1ef079bb0, 452cb584c9ff.
