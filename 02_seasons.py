import json, sys, os, collections, random, re, csv
out_dir = sys.argv[1]
clean = json.load(open(os.path.join(out_dir, 'clean.json'), encoding='utf-8'))
SEASONS = {'春': 'spring', '夏': 'summer', '秋': 'autumn', '冬': 'winter'}

# phrases where 春/夏/秋/冬 is not the season, removed before matching
NONSEASONAL = [
    '千秋', '秋千', '春秋',                   # "a thousand years"; swing; "years / annals"
    '青春',                                   # youth
    '春梦',                                   # "spring dream" = a fleeting illusion
    '小春',                                   # "little spring" = the 10th lunar month
    '春葱', '春笋',                           # metaphors for slender fingers
    '长春',                                   # "ever-spring", used in birthday blessings
    '春官',                                   # official title (Ministry of Rites)
    '秋娘', '秋波',                           # a courtesan's name; "autumn waves" = a glance
    '麦秋',                                   # wheat harvest = early summer
    '华夏', '夷夏', '西夏', '中夏', '诸夏',   # "China", "Chinese and barbarians", Western Xia
    '冬冬', '冬鼓', '冬青',                   # drum sound; drum; holly tree
]
def strip_nonseasonal(text):
    for w in NONSEASONAL: text = text.replace(w, '')
    return text

for r in clean:
    text = ''.join(r['sents'])
    r['text'] = text
    r['seasons'] = [s for s in SEASONS if s in strip_nonseasonal(text)]

cnt = collections.Counter(len(r['seasons']) for r in clean)
print('number of distinct season characters per poem:', dict(cnt))
single = collections.Counter(r['seasons'][0] for r in clean if len(r['seasons']) == 1)
print('single-season subsets:', {SEASONS[k]: v for k, v in single.items()})
multi = [r for r in clean if len(r['seasons']) >= 2]
print('multi-season poems:', len(multi))
print('combos:', collections.Counter(''.join(r['seasons']) for r in multi).most_common(8))

# how many poems each exclusion rule touches
rows = []
for w in NONSEASONAL:
    n = sum(1 for r in clean if w in r['text'])
    rows.append((w, n)); print(f'  excluded phrase {w}: {n} poems')
with open(os.path.join(out_dir, 'excluded_phrases.csv'), 'w', newline='', encoding='utf-8-sig') as f:
    csv.writer(f).writerows([('phrase', 'poems_containing_it')] + rows)
print('poems affected by the exclusion rules:', sum(1 for r in clean if strip_nonseasonal(r['text']) != r['text']))

for s in SEASONS:
    sub = [r for r in clean if r['seasons'] == [s]]
    print(SEASONS[s], 'poems', len(sub), 'chars', sum(len(r['text']) for r in sub))

# random sample of 50 for the manual check (seed 42)
random.seed(42)
cand = [r for r in clean if r['seasons']]
sample = random.sample(cand, 50)
lines = []
for r in sample:
    for sent in r['sents']:
        if any(s in strip_nonseasonal(sent) for s in SEASONS):
            lines.append(f"{r['author']}《{r['rhythmic']}》 {sent}"); break
open(os.path.join(out_dir, 'sample50.txt'), 'w', encoding='utf-8').write('\n'.join(lines))
json.dump(clean, open(os.path.join(out_dir, 'seasons.json'), 'w', encoding='utf-8'), ensure_ascii=False)
tunes = collections.Counter(r['rhythmic'] for r in clean if any(s in r['rhythmic'] for s in SEASONS))
print('tune titles with season character:', sum(tunes.values()), 'poems;', tunes.most_common(6))
