import json, sys, os, collections
out_dir = sys.argv[1]
data = json.load(open(os.path.join(out_dir, 'seasons.json'), encoding='utf-8'))
SEASONS = {'春': 'spring', '夏': 'summer', '秋': 'autumn', '冬': 'winter'}
STOP = set('，。、；：？！ 　')
def units(sents):
    uni, bi = collections.Counter(), collections.Counter()
    for s in sents:
        # split into clauses at punctuation so bigrams never cross a punctuation mark
        buf = ''
        for ch in s + '，':
            if ch in '，。、；：？！“”‘’（）「」『』…— □':   # □ = missing character in the source: no bigram is built across it
                for i, c in enumerate(buf):
                    uni[c] += 1
                    if i + 1 < len(buf): bi[buf[i:i+2]] += 1
                buf = ''
            else:
                buf += ch
    return uni, bi
cnt = {}; size = {}; dfc = {}   # dfc: in how many different poems each unit occurs
for s in SEASONS:
    uni, bi = collections.Counter(), collections.Counter(); n = 0
    du, db = collections.Counter(), collections.Counter()
    for r in data:
        if r['seasons'] == [s]:
            u, b = units(r['sents']); uni.update(u); bi.update(b); n += sum(u.values())
            du.update(u.keys()); db.update(b.keys())
    cnt[s] = (uni, bi); size[s] = n; dfc[s] = (du, db)
print('characters per subset', {SEASONS[k]: v for k, v in size.items()})
MIN = 3          # minimum number of occurrences in the season subset
MIN_POEMS = 3    # ... and the expression must occur in at least this many different poems
res = {}
for kind, idx in (('char', 0), ('bigram', 1)):
    for s in SEASONS:
        tc = cnt[s][idx]
        oc = collections.Counter()
        for o in SEASONS:
            if o != s: oc.update(cnt[o][idx])
        osize = sum(size[o] for o in SEASONS if o != s)
        rows = []
        for w, c in tc.items():
            if c < MIN or dfc[s][idx][w] < MIN_POEMS or any(x in w for x in SEASONS): continue
            f1 = c / size[s] * 1000; f0 = oc.get(w, 0) / osize * 1000
            rows.append((f1 - f0, w, c, round(f1, 2), round(f0, 2)))
        rows.sort(reverse=True)
        res[(kind, s)] = rows[:25]
for s in SEASONS:
    print('\n==', SEASONS[s], '== top bigrams (diff, bigram, count, per1000 in season, per1000 elsewhere)')
    for d, w, c, f1, f0 in res[('bigram', s)][:15]: print(f'{w}\t{c}\t{f1}\t{f0}')
    print('-- top single chars:', ' '.join(f'{w}({c})' for d, w, c, f1, f0 in res[('char', s)][:15]))
json.dump({f'{k[0]}_{SEASONS[k[1]]}': v for k, v in res.items()}, open(os.path.join(out_dir, 'distinctive.json'), 'w', encoding='utf-8'), ensure_ascii=False)
