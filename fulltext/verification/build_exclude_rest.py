"""Second-stage sheet: all LLM excludes not yet human-checked (the 20% sample found 11/62 wrong)."""
import openpyxl, sys
from pathlib import Path
sys.argv=['x']; src=Path(__file__).read_text()
ns={'__file__': str(Path(__file__).with_name('build_verification.py'))}; exec(Path(__file__).with_name('build_verification.py').read_text().split("k = 0\ndef sheet")[0], ns)
L, pilot, C, S = ns['L'], ns['pilot'], ns['C'], ns['S']
done=set()
wb0=openpyxl.load_workbook(Path(__file__).with_name('ft_human_verification.xlsx'), read_only=True)
for r in wb0['4_exclude_sample'].iter_rows(min_row=2, values_only=True): done.add(r[1])
rest=sorted((i for i,d in L.items() if d['decision']=='exclude' and i not in pilot and i not in done), key=lambda i:(L[i].get('exclusion_code') or '', i))
wb=ns['wb']
for n in list(wb.sheetnames):
    if n not in ('How to fill','lists'): del wb[n]
h=wb['How to fill']; h.delete_rows(1,h.max_row)
h['A1']="Remaining LLM excludes (not in the 20% sample). The sample showed 11/62 (18%) wrongly excluded, mostly E3 where ages were in a table. For each row: check = agree (exclusion correct) or change (+ final_decision, final_exclusion_code, notes)."
h['A2']="Sorted by LLM exclusion code. For E3 rows, look at Table 1 / participants section for disease-group and whole-sample ages."
exec("k = 0\ndef sheet"+Path(__file__).with_name('build_verification.py').read_text().split("k = 0\ndef sheet")[1].split("sheet('1_unclear'")[0], ns)
ns['sheet']('5_exclude_rest', rest, ns['ALL'], ns['HUM_FULL'], 'check', '"agree,change"')
wb.save(Path(__file__).with_name('ft_human_verification_excludes_rest.xlsx')); print(len(rest))
