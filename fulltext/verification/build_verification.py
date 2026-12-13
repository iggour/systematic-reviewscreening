"""Build the human-verification workbook (plan B): all decisions checked, fields checked on a 20% random sample."""
import json, csv, random, math, os, re
from difflib import SequenceMatcher
from pathlib import Path
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.worksheet.datavalidation import DataValidation

FT = Path(__file__).resolve().parent.parent
V = 'ft-v2.1-2026-12-11'; SEED = 20261211
L = {}
for l in open(FT / 'ft_llm.jsonl'):
    d = json.loads(l)
    if d.get('prompt_version') == V: L[d['id']] = d
pilot = {x.strip() for x in open(FT / 'pilot_ids.txt') if x.strip()}
C = {r['id']: r for r in csv.DictReader(open(FT.parent / 'screening_v2/output/fulltext_candidates.csv', encoding='utf-8-sig'))}
S = {r['id']: r for r in csv.DictReader(open(FT / 'fulltext_sources.csv', encoding='utf-8-sig'))}

def norm(s): return re.sub(r'[^a-z0-9]', '', re.sub(r'-\s+', '', (s or '').lower().replace('[table]', '')))
def quote_status(q, text):
    q = norm(q)
    if not q: return 'empty'
    if q in text: return 'ok'
    m = SequenceMatcher(None, text, q, autojunk=False).find_longest_match(0, len(text), 0, len(q))
    return 'approx' if m.size >= 0.8 * len(q) else 'NOT_FOUND'

def rel(p):
    if not p: return ''
    if '/mnt/Zotero/' in p: return '../../../../Zotero/' + p.split('/mnt/Zotero/')[1]
    return '../' + p.split('/mnt/evidence map/fulltext/')[1]

def j(v): return '; '.join(map(str, v)) if isinstance(v, list) else ('' if v is None else v)

for i, d in L.items():
    t = norm((FT / 'text' / f'{i}.txt').read_text('utf-8', 'ignore'))
    d['q_age'] = quote_status(d.get('evidence_age'), t); d['q_ai'] = quote_status(d.get('evidence_ai'), t)
    fl = []
    if d['q_age'] == 'NOT_FOUND' and (d.get('evidence_age') or '').startswith('[table]'): fl.append('age from table')
    elif d['q_age'] == 'NOT_FOUND': fl.append('quote not in text')
    if d['q_ai'] == 'NOT_FOUND' and 'quote not in text' not in fl: fl.append('quote not in text')
    if d['q_age'] == 'empty' and d.get('age_criterion') != 'dataset': fl.append('no age quote')
    if d.get('age_criterion') == 'dataset': fl.append('age by dataset')
    if (d.get('reason') or '').startswith('[dataset age rule; safeguard'): fl.append('auto-restored')
    d['flags'] = '; '.join(fl)

un = sorted((i for i, d in L.items() if d['decision'] == 'unclear' and i not in pilot), key=lambda i: (L[i].get('category') or '', i))
inc = sorted(i for i, d in L.items() if d['decision'] == 'include' and i not in pilot)
exc = sorted(i for i, d in L.items() if d['decision'] == 'exclude' and i not in pilot)
random.seed(SEED)
field_samp = sorted(random.sample(inc, math.ceil(0.2 * len(inc))))
exc_samp = sorted(random.sample(exc, math.ceil(0.2 * sum(1 for d in L.values() if d['decision'] == 'exclude'))))
dec_only = sorted((i for i in inc if i not in set(field_samp)), key=lambda i: ('quote not in text' not in L[i]['flags'], L[i]['flags'] == '', L[i].get('category') or '', i))

ALL = ['decision', 'exclusion_code', 'reason', 'evidence_age', 'evidence_ai', 'category', 'condition', 'age_criterion', 'age_summary',
       'modality', 'ai_paradigm', 'algorithms', 'task', 'validation', 'n_total', 'n_cases', 'n_controls', 'centres', 'datasets',
       'code_available', 'data_available', 'explainability', 'corresponding_country']
SHORT = ['decision', 'reason', 'evidence_age', 'evidence_ai', 'category', 'condition', 'age_criterion', 'age_summary', 'datasets']
HUM_FULL = ['check', 'final_decision', 'final_exclusion_code', 'corrections', 'notes']
HUM_DEC = ['decision_ok', 'final_decision', 'final_exclusion_code', 'notes']
CODES = ['E1_NOT_AI', 'E2_NOT_NEUROIMAGING', 'E3_NOT_PAEDIATRIC', 'E4A_ACQUIRED_INJURY', 'E4B_EPILEPSY_NO_DEV_CAUSE', 'E4C_CEREBRAL_PALSY',
         'E4D_PSYCHIATRIC_NON_NDD', 'E4E_NO_TARGET_DISORDER', 'E4F_OTHER_CONDITION', 'E5_PUBLICATION_TYPE', 'E6_ANIMAL']
ARIAL = Font(name='Arial'); BOLD = Font(name='Arial', bold=True); LINK = Font(name='Arial', color='0563C1', underline='single')
YEL = PatternFill('solid', fgColor='FFF2CC')
W = {'title': 45, 'ai_reason': 38, 'ai_evidence_age': 40, 'ai_evidence_ai': 40, 'corrections': 35, 'notes': 30, 'flags': 22,
     'ai_condition': 18, 'ai_algorithms': 18, 'ai_datasets': 18, 'ai_age_summary': 18}

wb = Workbook(); h = wb.active; h.title = 'How to fill'
lines = [
 "Human verification of LLM full-text screening (DeepSeek, prompt ft-v2.1-2026-12-11). Fill only the yellow columns. ai_* = LLM output.",
 "Plan: every eligibility decision is checked by a human; extracted fields are checked in full on a random 20% of includes (seed 20261211); 20% of LLM excludes are re-checked.",
 "",
 "1_unclear - LLM could not decide. Fill final_decision (include/exclude) for every row; if exclude, give final_exclusion_code; if include, also fill corrections for wrong fields.",
 "2_include_decision - decision check only. Open the PDF, confirm the age quote and the AI quote support inclusion (paediatric, AI model, brain imaging, target disorder). decision_ok = yes, or no + final_decision/code. Do NOT check other fields here. Rows with flags are sorted first.",
 "3_include_fields - full check: decision AND every ai_* field. check = agree / change; corrections as field=value | field=value (e.g. modality=fMRI | ai_paradigm=hybrid).",
 "4_exclude_sample - confirm the exclusion. check = agree / change (+ final_decision, final_exclusion_code).",
 "",
 "flags: 'quote not in text' = code could not find the LLM quote in the extracted text (check carefully, listed first); 'age from table' = age quote taken from a table (tables are flattened in the text, so check the table in the PDF); 'no age quote'; 'age by dataset' = no ages reported, age taken from the public dataset (ABIDE, ADHD-200, ABCD, HBN/WiDS, dHCP, PNC); 'auto-restored' = include restored after a code fix.",
 "q_age / q_ai: ok = quote found word for word; approx = >=80% found; NOT_FOUND; empty.",
 "Common LLM errors in the pilot: modality (T1 used only for registration is NOT sMRI); ai_paradigm boundaries; leave-one-site-out within one dataset = cross_validation_only, not external_test.",
 "age_criterion: a all <18; b separately analysed <18 subgroup; c mean/median <18; dataset; not_met; not_reported.",
]
for n, t in enumerate(lines, 1): h.cell(n, 1, t).alignment = Alignment(wrap_text=True); h.cell(n, 1).font = ARIAL
h.column_dimensions['A'].width = 150
ls = wb.create_sheet('lists'); [ls.cell(n, 1, c) for n, c in enumerate(CODES, 1)]; ls.sheet_state = 'hidden'

k = 0
def sheet(name, ids, fields, hum, checkcol, checkvals):
    global k
    ws = wb.create_sheet(name)
    hdr = ['k', 'id', 'title', 'year', 'PDF', 'DOI', 'flags', 'q_age', 'q_ai'] + ['ai_' + f for f in fields] + hum
    ws.append(hdr)
    for i in ids:
        k += 1; d = L[i]; c = C[i]; p = rel(S.get(i, {}).get('path', ''))
        doi = ('https://doi.org/' + c['doi']) if c['doi'] else ''
        ws.append([k, i, c['title'], c['year'], 'open PDF' if p else '', doi, d['flags'], d['q_age'], d['q_ai']] + [j(d.get(f)) for f in fields] + [''] * len(hum))
        r = ws.max_row
        for cell in ws[r]: cell.font = ARIAL
        if p: ws.cell(r, 5).hyperlink = p; ws.cell(r, 5).font = LINK
        if doi: ws.cell(r, 6).hyperlink = doi
    n = ws.max_row; col = {}
    for jx, hn in enumerate(hdr, 1):
        cl = ws.cell(1, jx).column_letter; col[hn] = cl; ws.cell(1, jx).font = BOLD
        ws.column_dimensions[cl].width = W.get(hn, 12)
        if hn in hum:
            for rr in range(1, n + 1): ws.cell(rr, jx).fill = YEL
    for f, src in ((checkcol, checkvals), ('final_decision', '"include,exclude"'), ('final_exclusion_code', f'lists!$A$1:$A${len(CODES)}')):
        dv = DataValidation(type='list', formula1=src, allow_blank=True); ws.add_data_validation(dv); dv.add(f'{col[f]}2:{col[f]}{max(n, 2)}')
    ws.freeze_panes = 'D2'; ws.auto_filter.ref = f'A1:{col[hum[-1]]}{n}'

sheet('1_unclear', un, ALL, HUM_FULL, 'check', '"agree,change"')
sheet('2_include_decision', dec_only, SHORT, HUM_DEC, 'decision_ok', '"yes,no"')
sheet('3_include_fields', field_samp, ALL, HUM_FULL, 'check', '"agree,change"')
sheet('4_exclude_sample', exc_samp, ALL, HUM_FULL, 'check', '"agree,change"')
ws = wb.create_sheet('no_fulltext'); ws.append(['id', 'title', 'year', 'DOI', 'TA_stage', 'status'])
for i, s in S.items():
    if s['status'] != 'ok': c = C[i]; ws.append([i, c['title'], c['year'], c['doi'], c['final_ta'], s['status'] or 'no_fulltext'])
ws.column_dimensions['B'].width = 60
out = FT / 'verification' / 'ft_human_verification.xlsx'; wb.save(out)
import collections
fl = collections.Counter(f for i in dec_only for f in L[i]['flags'].split('; ') if f)
print(dict(unclear=len(un), include_decision=len(dec_only), include_fields=len(field_samp), exclude_sample=len(exc_samp)))
print('flags in decision sheet:', dict(fl), 'rows flagged:', sum(1 for i in dec_only if L[i]['flags']))
print('quote status (all includes):', collections.Counter(L[i]['q_age'] for i in inc), collections.Counter(L[i]['q_ai'] for i in inc))
