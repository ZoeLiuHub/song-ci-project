import json, glob, sys, re, collections, os
data_dir = sys.argv[1]; out_dir = sys.argv[2]
rows = []
for f in sorted(glob.glob(os.path.join(data_dir, 'ci.song.*.json'))):
    for d in json.load(open(f, encoding='utf-8')):
        rows.append({'author': d['author'], 'rhythmic': d['rhythmic'],
                     'sents': [p for p in d['paragraphs']], 'file': os.path.basename(f)})
print('raw poems', len(rows))
# clean: empty texts, exact duplicates (same author, tune, text)
seen = set(); clean = []; empty = 0; dup = 0
for r in rows:
    text = ''.join(r['sents'])
    if not text.strip():
        empty += 1; continue
    key = (r['author'], r['rhythmic'], text)
    if key in seen:
        dup += 1; continue
    seen.add(key); clean.append(r)
print('empty', empty, 'exact duplicates', dup, 'kept', len(clean))
json.dump(clean, open(os.path.join(out_dir, 'clean.json'), 'w', encoding='utf-8'), ensure_ascii=False)
auth = collections.Counter(r['author'] for r in clean)
print('authors', len(auth))
tot = len(clean)
print('top10 authors:', [(a, n, round(100*n/tot,1)) for a, n in auth.most_common(10)])
top10 = sum(n for _, n in auth.most_common(10)); print('top10 share %', round(100*top10/tot,1))
top50 = sum(n for _, n in auth.most_common(50)); print('top50 share %', round(100*top50/tot,1))
print('unknown/anonymous:', {k: v for k, v in auth.items() if k in ('无名氏', '佚名', '')})
lens = [len(''.join(r['sents'])) for r in clean]
import statistics
print('chars per poem: median', statistics.median(lens), 'mean', round(statistics.mean(lens),1), 'min', min(lens), 'max', max(lens), 'total chars', sum(lens))
# traditional characters check
trad = set('愁無風為說這個來時國學會長開見')
c = sum(1 for r in clean if any(ch in ''.join(r['sents']) for ch in '無風為說這個來時國學會長開見'))
print('poems containing common traditional-only chars:', c)
