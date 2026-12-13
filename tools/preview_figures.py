"""Quick matplotlib previews of the R figures (same counting rules), for machines without R.
Run from the repository root: python3 tools/preview_figures.py  -> figures/preview_*.png"""
import pandas as pd, numpy as np, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 8, 'axes.spines.top': False, 'axes.spines.right': False})
d = pd.read_csv('fulltext/final/included_studies.csv', encoding='utf-8-sig')
d = d[(d.year >= 2015) & (d.year <= 2025)]
def explode(df, c): x = df.assign(**{c: df[c].fillna('').str.split(r';\s*')}).explode(c); return x[x[c] != '']
LP = {'classical_ML': 'Classical ML', 'deep_learning': 'Deep learning', 'hybrid': 'Hybrid'}
PP = {'Classical ML': '#4198AC', 'Deep learning': '#ED8D5A', 'Hybrid': '#ECB66C'}
from matplotlib.colors import LinearSegmentedColormap
COOL = LinearSegmentedColormap.from_list('cool', ['#F2F8F6', '#BFDFD2', '#7BC0CD', '#4198AC'])
LM = dict(sMRI='sMRI', fMRI='fMRI', dMRI='dMRI', MRS='MRS', PET='PET', CT='CT', cranial_US='Cranial US', fetal_US='Fetal US',
          fetal_MRI='Fetal MRI', fNIRS='fNIRS', other='Other')
LT = dict(classification='Classification', outcome_prediction='Outcome prediction', severity_regression='Severity regression',
          segmentation='Segmentation', detection_localisation='Detection / localisation', subtyping='Subtyping',
          feature_extraction='Feature extraction')
LC = dict(NDD='NDD', NDD_OUTCOME='NDD outcome', CBM='CBM', IEM='IEM')
cm = 1 / 2.54
# 1 trend
t = d[d.ai_paradigm.isin(LP)].groupby(['year', 'ai_paradigm']).size().unstack(fill_value=0).reindex(range(2015, 2026), fill_value=0)
fig, ax = plt.subplots(figsize=(14 * cm, 9 * cm))
for k, lab in LP.items(): ax.plot(t.index, t.get(k, 0), '-o', ms=3, lw=1.4, color=PP[lab], label=lab)
ax.set_xticks(range(2015, 2026)); ax.set_xlabel('Publication year'); ax.set_ylabel('Number of studies'); ax.set_ylim(0); ax.legend(frameon=False)
fig.tight_layout(); fig.savefig('figures/preview_trend_by_paradigm.png', dpi=200); plt.close(fig)
# 2 bubble
mt = explode(explode(d, 'modality'), 'task').drop_duplicates(['id', 'modality', 'task']).groupby(['modality', 'task']).size()
mods = [m for m in LM if m in mt.index.get_level_values(0)]; tasks = list(LT)[::-1]
fig, ax = plt.subplots(figsize=(16 * cm, 10 * cm))
for (m, tk), n in mt.items():
    if m in mods and tk in LT:
        x, y = mods.index(m), tasks.index(tk)
        ax.scatter(x, y, s=n * 2.2, color='#7BC0CD', edgecolor='#4198AC', lw=0.3, alpha=0.85); ax.text(x, y, n, ha='center', va='center', fontsize=6)
ax.set_xticks(range(len(mods)), [LM[m] for m in mods], rotation=45, ha='right'); ax.set_yticks(range(len(tasks)), [LT[t_] for t_ in tasks])
ax.set_xlim(-0.6, len(mods) - 0.4); ax.set_ylim(-0.6, len(tasks) - 0.4); ax.grid(color='0.92'); ax.set_axisbelow(True); ax.set_xlabel('Imaging modality')
fig.tight_layout(); fig.savefig('figures/preview_modality_task_bubble.png', dpi=200); plt.close(fig)
# 3 heatmap
ct = explode(d, 'task').drop_duplicates(['id', 'task']).groupby(['category', 'condition_group', 'task']).size().unstack(fill_value=0).reindex(columns=list(LT), fill_value=0)
order = d.condition_group.value_counts()
rows = []
for c in LC:
    sub = ct.loc[c] if c in ct.index.get_level_values(0) else None
    if sub is not None: rows += [(c, g) for g in sorted(sub.index, key=lambda g: -order[g])]
M = np.array([ct.loc[r].values for r in rows])
fig, ax = plt.subplots(figsize=(17 * cm, 12 * cm))
from matplotlib.colors import LogNorm
COOL.set_bad('#F7F7F7')
im = ax.imshow(np.ma.masked_equal(M, 0), cmap=LinearSegmentedColormap.from_list('c2', ['#BFDFD2', '#7BC0CD', '#4198AC']), norm=LogNorm(1, M.max()), aspect='auto')
im.cmap.set_bad('#F7F7F7')
for i in range(M.shape[0]):
    for j in range(M.shape[1]):
        if M[i, j]: ax.text(j, i, M[i, j], ha='center', va='center', fontsize=6, color='white' if M[i, j] > 150 else 'black')
ax.set_xticks(range(len(LT)), LT.values(), rotation=45, ha='right'); ax.set_yticks(range(len(rows)), [f'{LC[c]} | {g}' for c, g in rows])
for s in ax.spines.values(): s.set_visible(False)
cb = fig.colorbar(im, ax=ax, fraction=0.03); cb.set_ticks([1, 10, 100, 500], labels=[1, 10, 100, 500]); cb.set_label('Studies')
fig.tight_layout(); fig.savefig('figures/preview_condition_task_heatmap.png', dpi=200); plt.close(fig)
# 4 composition
tc = explode(d, 'task').drop_duplicates(['id', 'task']).groupby(['category', 'task']).size().unstack(fill_value=0).reindex(index=list(LC), columns=list(LT), fill_value=0)
share = tc.div(tc.sum(1), axis=0); nst = d.category.value_counts()
pal = ["#4198AC", "#ED8D5A", "#7BC0CD", "#ECB66C", "#51999F", "#DBCB92", "#BFDFD2"]
fig, ax = plt.subplots(figsize=(14 * cm, 9 * cm)); bottom = np.zeros(len(LC))
for k, col in zip(LT, pal): ax.bar(range(len(LC)), share[k], 0.7, bottom=bottom, color=col, label=LT[k]); bottom += share[k].values
ax.set_xticks(range(len(LC)), [f'{LC[c]}\n(n={nst.get(c, 0)})' for c in LC]); ax.yaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1))
ax.set_ylabel('Share of task mentions'); ax.legend(frameon=False, bbox_to_anchor=(1, 1), loc='upper left')
fig.tight_layout(); fig.savefig('figures/preview_task_composition.png', dpi=200); plt.close(fig)
# 5 countries (bar preview; the R script draws the world map)
cn = d.corresponding_country.value_counts().head(15)[::-1]
fig, ax = plt.subplots(figsize=(12 * cm, 9 * cm)); ax.barh(cn.index, cn.values, color='#ED8D5A')
for y, v in enumerate(cn.values): ax.text(v + 3, y, v, va='center', fontsize=6)
ax.set_xlabel(f'Studies (corresponding author; {d.corresponding_country.nunique()} countries in total)')
fig.tight_layout(); fig.savefig('figures/preview_countries_top15.png', dpi=200); plt.close(fig)
# 6 PRISMA (same layout as r-scripts/06_prisma_flow.R)
import json
pc = json.load(open('fulltext/final/prisma_counts_all.json')); f = lambda x: f'{x:,}'
RL = dict(E1_NOT_AI='Not an AI model', E2_NOT_NEUROIMAGING='No quantitative brain imaging', E3_NOT_PAEDIATRIC='Not paediatric',
          E4A_ACQUIRED_INJURY='Acquired brain injury', E4B_EPILEPSY_NO_DEV_CAUSE='Epilepsy without developmental cause',
          E4C_CEREBRAL_PALSY='Cerebral palsy', E4D_PSYCHIATRIC_NON_NDD='Psychiatric disorder (non-NDD)',
          E4E_NO_TARGET_DISORDER='No target disorder', E4F_OTHER_CONDITION='Other condition', E5_PUBLICATION_TYPE='Publication type',
          E6_ANIMAL='Animal study', E7_NOT_ENGLISH='Not in English', E8_PUBLISHED_AFTER_2025='Published after 2025', NOT_CODED='Not coded')
ftr = sorted(pc['ft_excluded_by_reason'].items(), key=lambda kv: -kv[1])
inc = pc['included_by_category']
B = [(3.6, 10.0, 4.6, 1.4, 0, f"Records identified from databases (n = {f(pc['identified_total'])})\n" + '\n'.join(f'{k} (n = {f(v)})' for k, v in pc['identified'].items())),
     (9.2, 10.0, 5.0, 1.0, 1, f"Records removed before screening:\nDuplicates (n = {f(pc['duplicates_removed'])})"),
     (3.6, 8.1, 4.6, 0.7, 0, f"Records screened (title/abstract)\n(n = {f(pc['screened'])})"),
     (9.2, 8.1, 5.0, 0.7, 1, f"Records excluded\n(n = {f(pc['ta_excluded'])})"),
     (3.6, 6.6, 4.6, 0.7, 0, f"Reports sought for retrieval\n(n = {f(pc['sought'])})"),
     (9.2, 6.6, 5.0, 1.1, 1, f"Reports not retrieved (n = {f(pc['not_retrieved'] + pc['unreadable'])})\nNot available (n = {f(pc['not_retrieved'])})\nImage-only PDF (n = {f(pc['unreadable'])})"),
     (3.6, 5.0, 4.6, 0.7, 0, f"Reports assessed for eligibility\n(n = {f(pc['assessed'])})"),
     (9.2, 4.3, 5.0, 3.0, 1, f"Reports excluded (n = {f(pc['ft_excluded'])})\n" + '\n'.join(f'{RL.get(k, k)} (n = {f(v)})' for k, v in ftr)),
     (3.6, 1.6, 4.6, 1.4, 0, f"Studies included in review (n = {f(pc['included'])})\n" + '\n'.join(f'{LC[k]} (n = {f(inc.get(k, 0))})' for k in LC))]
fig, ax = plt.subplots(figsize=(18 * cm, 19 * cm)); ax.set_xlim(0.2, 11.8); ax.set_ylim(0.7, 10.8); ax.axis('off')
for y0, y1, lab in ((9.2, 10.8, 'Identification'), (2.6, 8.6, 'Screening'), (0.8, 2.4, 'Included')):
    ax.add_patch(plt.Rectangle((0.3, y0), 0.5, y1 - y0, color='#4198AC')); ax.text(0.55, (y0 + y1) / 2, lab, rotation=90, ha='center', va='center', color='white', weight='bold', fontsize=8)
for x, y, w, h, side, lab in B:
    ax.add_patch(plt.Rectangle((x - w / 2, y - h / 2), w, h, fill=False, ec='#ED8D5A' if side else '#4198AC', lw=1))
    ax.text(x, y, lab, ha='center', va='center', fontsize=7, linespacing=1.15)
for x, y, x2, y2 in [(3.6, 9.3, 3.6, 8.45), (5.9, 10, 6.7, 10), (3.6, 7.75, 3.6, 6.95), (5.9, 8.1, 6.7, 8.1), (3.6, 6.25, 3.6, 5.35),
                     (5.9, 6.6, 6.7, 6.6), (3.6, 4.65, 3.6, 2.3), (5.9, 5.0, 6.7, 5.0)]:
    ax.annotate('', (x2, y2), (x, y), arrowprops=dict(arrowstyle='-|>', lw=0.8, color='black'))
fig.savefig('figures/preview_prisma_flow.png', dpi=200, bbox_inches='tight'); plt.close(fig)
print('ok', len(d))
