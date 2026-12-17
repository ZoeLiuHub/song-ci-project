# Step 5: all characters and bigrams in at least MIN_POEMS poems of a season, into one Excel file
import json, sys, os, collections
import pandas as pd
out_dir = sys.argv[1]
MIN_POEMS = 3   # an expression must occur in at least 3 different poems of the season to be listed
data = json.load(open(os.path.join(out_dir, 'seasons.json'), encoding='utf-8'))
SEASONS = {'春': 'spring', '夏': 'summer', '秋': 'autumn', '冬': 'winter'}
def units(sents):
    uni, bi = collections.Counter(), collections.Counter()
    for s in sents:
        buf = ''
        for ch in s + '，':
            if ch in '，。、；：？！“”‘’（）「」『』…— □':   # □ = missing character in the source: no bigram is built across it
                for i, c in enumerate(buf):
                    uni[c] += 1
                    if i + 1 < len(buf): bi[buf[i:i+2]] += 1
                buf = ''
            else: buf += ch
    return uni, bi
cnt, size, npoem, dfc = {}, {}, {}, {}
for s in SEASONS:
    uni, bi = collections.Counter(), collections.Counter(); n = 0; p = 0
    du, db = collections.Counter(), collections.Counter()
    for r in data:
        if r['seasons'] == [s]:
            u, b = units(r['sents']); uni.update(u); bi.update(b); n += sum(u.values()); p += 1
            du.update(u.keys()); db.update(b.keys())
    cnt[s] = (uni, bi); size[s] = n; npoem[s] = p; dfc[s] = (du, db)
writer = pd.ExcelWriter(os.path.join(out_dir, 'all_results.xlsx'), engine='openpyxl')
notes = pd.DataFrame({'sheet / column': [
    'Sheets', 'bigram_<season>', 'char_<season>', '',
    'expression', 'count_in_season', 'poems_in_season', 'per1000_in_season', 'count_elsewhere', 'per1000_elsewhere',
    'diff_per1000', 'has_season_char', 'Filter', '', 'Sizes'],
  'meaning': [
    'one sheet per season and unit (character or bigram), sorted by diff_per1000, largest first',
    'two adjacent characters inside one clause (never across punctuation)',
    'single characters',
    '',
    'the character or bigram',
    'times it occurs in the poems of this season (poems with exactly one season character)',
    'number of different poems of this season in which it occurs',
    'count_in_season / characters in this season subset x 1000',
    'times it occurs in the poems of the other three seasons combined',
    'count_elsewhere / characters in the other three subsets x 1000',
    'per1000_in_season minus per1000_elsewhere (the measure used to rank expressions in the plan)',
    'TRUE if the expression contains 春/夏/秋/冬 (excluded from the shortlist in the plan, but shown here)',
    'only expressions occurring in at least %d different poems of the season are listed (summer and winter subsets are small, so this removes one-poem chance words)' % MIN_POEMS,
    '',
    '; '.join(f'{SEASONS[s]}: {npoem[s]} poems, {size[s]} characters' for s in SEASONS)]})
notes.to_excel(writer, sheet_name='README', index=False)
tot = {}
for s in SEASONS:
    for kind, idx in (('bigram', 1), ('char', 0)):
        oc = collections.Counter()
        for o in SEASONS:
            if o != s: oc.update(cnt[o][idx])
        osize = sum(size[o] for o in SEASONS if o != s)
        rows = []
        for w, c in cnt[s][idx].items():
            if dfc[s][idx][w] < MIN_POEMS: continue
            f1 = c / size[s] * 1000; f0 = oc.get(w, 0) / osize * 1000
            rows.append([w, c, dfc[s][idx][w], round(f1, 3), oc.get(w, 0), round(f0, 3), round(f1 - f0, 3), any(x in w for x in SEASONS)])
        df = pd.DataFrame(rows, columns=['expression', 'count_in_season', 'poems_in_season', 'per1000_in_season', 'count_elsewhere', 'per1000_elsewhere', 'diff_per1000', 'has_season_char'])
        df = df.sort_values('diff_per1000', ascending=False)
        df.to_excel(writer, sheet_name=f'{kind}_{SEASONS[s]}', index=False)
        ws = writer.sheets[f'{kind}_{SEASONS[s]}']; ws.freeze_panes = 'A2'; ws.auto_filter.ref = ws.dimensions
        ws.column_dimensions['A'].width = 14
        for col in 'BCDEFGH': ws.column_dimensions[col].width = 18
        tot[(kind, s)] = len(df)

ws = writer.sheets['README']; ws.column_dimensions['A'].width = 24; ws.column_dimensions['B'].width = 120
writer.close()
print('rows per sheet (>= %d poems):' % MIN_POEMS, {f'{k[0]}_{SEASONS[k[1]]}' if False else f'{k[0]}_{SEASONS[k[1]] if k[1] in SEASONS else k[1]}': v for k, v in tot.items()})
