"""Merge LLM full-text output (ft-v2.1) with all human verification into the final decision/extraction tables."""
import json, csv, re, collections
from pathlib import Path
import openpyxl
FT = Path(__file__).resolve().parent.parent; OUT = FT / 'final'
V = 'ft-v2.1-2026-12-11'
L = {}
for l in open(FT / 'ft_llm.jsonl'):
    d = json.loads(l)
    if d.get('prompt_version') == V: L[d['id']] = d
C = {r['id']: r for r in csv.DictReader(open(FT.parent / 'screening_v2/output/fulltext_candidates.csv', encoding='utf-8-sig'))}
S = {r['id']: r for r in csv.DictReader(open(FT / 'fulltext_sources.csv', encoding='utf-8-sig'))}
FIELDS = ['category', 'condition', 'age_criterion', 'age_summary', 'age_bands', 'modality', 'ai_paradigm', 'algorithms', 'task',
          'design_timing', 'design_temporal', 'validation', 'n_total', 'n_cases', 'n_controls', 'centres', 'datasets',
          'code_available', 'data_available', 'explainability', 'corresponding_country']
def j(v): return '; '.join(map(str, v)) if isinstance(v, list) else ('' if v is None else v)
def rows(path, sheet):
    ws = openpyxl.load_workbook(path, read_only=True)[sheet]; it = ws.iter_rows(values_only=True); h = next(it)
    return [dict(zip(h, r)) for r in it if r[1]]
def apply(rec, corr):
    for part in re.split(r'\s*\|\s*', corr or ''):
        m = re.match(r'\s*(?:ai_)?([a-z_]+)\s*=\s*(.*)$', part.strip())
        f = m and (m.group(1) if m.group(1) in FIELDS else 'ai_' + m.group(1) if 'ai_' + m.group(1) in FIELDS else None)
        if f: rec[f] = m.group(2).strip().rstrip('\\').strip()
        elif part.strip() and not re.match(r'\s*ai_(decision|exclusion_code|reason)\b', part): print('unparsed correction:', rec['id'], part)
final = {}
def base(i):
    d = L[i]; return {'id': i, **{f: j(d.get(f)) for f in FIELDS}, 'llm_decision': d['decision'], 'llm_exclusion_code': d.get('exclusion_code') or ''}
VF = FT / 'verification' / 'ft_human_verification.xlsx'; VE = FT / 'verification' / 'ft_human_verification_excludes_rest.xlsx'
for sheet, path, level in (('1_unclear', VF, 'full_field'), ('3_include_fields', VF, 'full_field'), ('4_exclude_sample', VF, 'full_field'),
                           ('5_exclude_rest', VE, 'full_field'), ('2_include_decision', VF, 'decision_only')):
    for r in rows(path, sheet):
        rec = base(r['id'])
        if sheet == '2_include_decision':
            dec = 'include' if r['decision_ok'] == 'yes' else 'exclude'
        else:
            dec = r['final_decision'] or ('exclude' if r['check'] == 'agree' and rec['llm_decision'] == 'exclude' else rec['llm_decision'])
            apply(rec, r.get('corrections'))
        code = (r.get('final_exclusion_code') or (rec['llm_exclusion_code'] if rec['llm_decision'] == 'exclude' else '')) if dec == 'exclude' else ''
        rec.update(final_decision=dec, final_exclusion_code=code, verification=level, sheet=sheet, human_notes=r.get('notes') or '')
        final[r['id']] = rec
# pilot: independent human coding
for r in rows(FT / 'pilot' / 'ft_pilot_human.xlsx', 'Pilot'):
    rec = base(r['id'])
    for f in FIELDS:
        if f in r and r[f] not in (None, ''): rec[f] = str(r[f])
    rec.update(final_decision=r['decision'], final_exclusion_code=(r['exclusion_code'] or '') if r['decision'] == 'exclude' else '',
               verification='pilot_independent', sheet='pilot', human_notes=r.get('notes') or '')
    final[r['id']] = rec
for o in csv.DictReader(open(OUT / 'manual_overrides.csv', encoding='utf-8')):
    r = final[o['id']]; v = o['value']
    r[o['field']] = (r[o['field']] + '; ' + v[1:]) if v.startswith('+') and r[o['field']] else v.lstrip('+')
missing = [i for i in L if i not in final]; assert not missing, missing
bad = collections.Counter(r['final_decision'] for r in final.values() if r['final_decision'] not in ('include', 'exclude'))
assert not bad, bad
assert all(r['final_exclusion_code'] for r in final.values() if r['final_decision'] == 'exclude')
# ---- normalise controlled vocabularies (human corrections sometimes carry comments) ----
VOCAB = {'age_criterion': ['a', 'b', 'c', 'dataset', 'not_met', 'not_reported'],
         'ai_paradigm': ['classical_ML', 'deep_learning', 'hybrid', 'none'],
         'validation': ['cross_validation_only', 'hold_out', 'external_test', 'prospective_validation', 'none', 'unclear'],
         'centres': ['single', 'multi', 'unclear'], 'code_available': ['yes', 'no', 'on_request'],
         'data_available': ['yes', 'no', 'on_request', 'public_dataset'], 'explainability': ['yes', 'no'],
         'design_timing': ['retrospective', 'prospective', 'unclear'], 'design_temporal': ['cross_sectional', 'longitudinal', 'unclear']}
MULTI = {'modality': ['sMRI', 'fMRI', 'dMRI', 'MRS', 'PET', 'SPECT', 'CT', 'cranial_US', 'fetal_US', 'fetal_MRI', 'fNIRS', 'other'],
         'task': ['classification', 'outcome_prediction', 'severity_regression', 'segmentation', 'detection_localisation', 'subtyping', 'feature_extraction']}
SYN = {'not stated': 'no', 'not reported': 'no'}
COUNTRY = {'USA': 'United States', 'US': 'United States', 'UK': 'United Kingdom', 'Korea': 'South Korea', 'Republic of Korea': 'South Korea'}
def first_token(v, allowed):
    v = SYN.get(str(v).strip(), str(v).strip())
    for a in allowed:
        if v == a or v.startswith(a + ' ') or v.startswith(a + '('): return a
    return v
def cond_group(cat, cond):
    c = (cond or '').lower()
    if cat in ('NDD', 'NDD_OUTCOME'):
        asd = 'autis' in c or 'asd' in c; adhd = 'adhd' in c or 'attention' in c
        if cat == 'NDD_OUTCOME': return 'NDD outcome'
        if asd and adhd: return 'ASD + ADHD'
        if asd: return 'ASD'
        if adhd: return 'ADHD'
        if re.search(r'dyslex|dyscalc|reading|learning dis|math', c): return 'Specific learning disorder'
        if re.search(r'tourette|tic', c): return 'Tic disorders'
        if re.search(r'intellectual|developmental delay|gdd', c): return 'ID / GDD'
        if re.search(r'language', c): return 'DLD'
        return 'Other NDD'
    if cat == 'CBM':
        if re.search(r'cortical dysplasia|fcd|polymicrogyr|cortical development|mcd|lissenceph|heteroto', c): return 'MCD / FCD'
        if re.search(r'tuberous|tsc', c): return 'TSC'
        if re.search(r'hydroceph|ventriculomeg|ventric', c) and 'agenesis' not in c: return 'Hydrocephalus / ventriculomegaly'
        if re.search(r'spina|neural tube|myelomening', c): return 'Neural tube defects'
        return 'Other / multiple CBM'
    if cat == 'IEM': return 'IEM'
    return 'Other'
for r in final.values():
    for f, allowed in VOCAB.items():
        r[f] = first_token(r[f], allowed) if r[f] else r[f]
        if r[f] and r[f] not in allowed: r[f] = 'unclear' if 'unclear' in allowed else r[f]
    for f, allowed in MULTI.items():
        vals = [first_token(x, allowed) for x in re.split(r'\s*;\s*', r[f] or '') if x.strip()]
        r[f] = '; '.join(dict.fromkeys(v if v in allowed else 'other' for v in vals))
    r['corresponding_country'] = COUNTRY.get((r['corresponding_country'] or '').strip(), (r['corresponding_country'] or '').strip())
    r['condition_group'] = cond_group(r['category'], r['condition'])
    r['year_flag'] = ''
    # decided 2026-12-13: eligibility by publication (issue) year; later years are excluded
    if int(C[r['id']]['year'] or 0) > 2025 and r['final_decision'] == 'include':
        r['final_decision'], r['final_exclusion_code'] = 'exclude', 'E8_PUBLISHED_AFTER_2025'
meta = ['title', 'year', 'first_author', 'journal', 'doi', 'pmid', 'source_db', 'final_ta']
cols = ['id'] + meta + ['final_decision', 'final_exclusion_code', 'condition_group'] + FIELDS + ['year_flag', 'verification', 'llm_decision', 'llm_exclusion_code', 'human_notes']
def write(name, recs):
    with open(OUT / name, 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.DictWriter(f, cols, extrasaction='ignore'); w.writeheader()
        for r in recs: w.writerow({**{m: C[r['id']].get(m, '') for m in meta}, **r})
allr = sorted(final.values(), key=lambda r: (r['final_decision'], r['category'], r['id']))
write('fulltext_decisions_all.csv', allr)
write('included_studies.csv', [r for r in allr if r['final_decision'] == 'include'])
not_assessed = [i for i in C if i not in L]
inc = [r for r in allr if r['final_decision'] == 'include']
counts = {'fulltext_sought': len(C), 'not_retrieved_or_unreadable': len(not_assessed), 'assessed': len(final),
          'excluded': collections.Counter(r['final_exclusion_code'] for r in allr if r['final_decision'] == 'exclude'),
          'included': len(inc), 'included_by_category': collections.Counter(r['category'] for r in inc),
          'included_age_by_dataset': sum(r['age_criterion'] == 'dataset' for r in inc),
          'included_verification': collections.Counter(r['verification'] for r in inc)}
json.dump(counts, open(OUT / 'prisma_fulltext_counts.json', 'w'), indent=1, default=dict)
# one file with every PRISMA 2020 number (identification -> included)
ta = json.load(open(FT.parent / 'screening_v2/output/prisma_counts.json'))
taf = list(csv.DictReader(open(FT.parent / 'screening_v2/output/title_abstract_final.csv', encoding='utf-8-sig')))
src = {k.split('_')[0]: v for k, v in ta['records_per_file'].items()}
prisma = {'identified': {'PubMed': src.get('pubmed'), 'Embase': src.get('embase'), 'IEEE Xplore': src.get('ieee')},
          'identified_total': ta['records_total'], 'duplicates_removed': ta['duplicates_removed'],
          'screened': ta['unique_records'],
          'ta_excluded': sum(r['final_ta'] == 'exclude' for r in taf),
          'ta_excluded_by_reason': collections.Counter((r['exclusion_code'] or 'NOT_CODED') for r in taf if r['final_ta'] == 'exclude'),
          'sought': len(C), 'not_retrieved': sum((S.get(i, {}).get('status') or 'no_fulltext') == 'no_fulltext' for i in not_assessed),
          'unreadable': sum((S.get(i, {}).get('status') or '') == 'too_little_text' for i in not_assessed),
          'assessed': len(final), 'ft_excluded': len(final) - len(inc),
          'ft_excluded_by_reason': counts['excluded'], 'included': len(inc),
          'included_by_category': counts['included_by_category']}
json.dump(prisma, open(OUT / 'prisma_counts_all.json', 'w'), indent=1, default=dict)
with open(OUT / 'not_retrieved.csv', 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.writer(f); w.writerow(['id', 'title', 'year', 'doi', 'final_ta', 'status'])
    for i in not_assessed: w.writerow([i, C[i]['title'], C[i]['year'], C[i]['doi'], C[i]['final_ta'], S.get(i, {}).get('status') or 'no_fulltext'])
print(json.dumps(counts, indent=1, default=dict))
