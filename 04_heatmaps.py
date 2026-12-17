# Step 4: heatmaps of the share of poems containing each word, per season
import json, sys, os, math, csv
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.colors import LinearSegmentedColormap
import numpy as np

out_dir = sys.argv[1]
data = json.load(open(os.path.join(out_dir, 'seasons.json'), encoding='utf-8'))

# pick a font that can show Chinese characters
for name in ['Microsoft YaHei', 'PingFang SC', 'Noto Sans CJK SC', 'Noto Sans CJK JP', 'SimHei', 'Heiti SC']:
    if any(f.name == name for f in font_manager.fontManager.ttflist):
        plt.rcParams['font.sans-serif'] = [name]; break
plt.rcParams['axes.unicode_minus'] = False

GROUPS = [('春', 'spring'), ('夏', 'summer'), ('秋', 'autumn'), ('冬', 'winter')]
groups = {s: [r for r in data if r['seasons'] == [s]] for s, _ in GROUPS}
groups['none'] = [r for r in data if not r['seasons']]          # reference: poems with no season character
cols = [s for s, _ in GROUPS] + ['none']
labels = {'春': '春 spring', '夏': '夏 summer', '秋': '秋 autumn', '冬': '冬 winter', 'none': 'no season\ncharacter'}

# fixed phrases such as 伤春 / 悲秋 are kept and counted as emotion words
FIXED = ['伤春', '悲秋', '伤秋', '悲春', '怨春', '愁春', '恨春', '愁秋', '怨秋']
# emotion words: (label, variants), a poem counts if it has any variant
EMOTION_ROWS = [('愁', ['愁']), ('悲', ['悲']), ('怨', ['怨']), ('泪', ['泪']), ('恨', ['恨']), ('凄', ['凄']), ('伤', ['伤']),
                ('断肠/肠断', ['断肠', '肠断']), ('断魂', ['断魂']), ('憔悴', ['憔悴']), ('孤', ['孤']), ('寂', ['寂']), ('哀', ['哀']),
                ('相思', ['相思']), ('惆怅', ['惆怅'])]
EMOTION = [v for _, vs in EMOTION_ROWS for v in vs]

# imagery words, chosen by hand from the season rankings
IMAGERY_GROUPS = [
    ('春 spring', ['东风', '芳草', '海棠', '桃花', '梨花', '杨柳', '落花', '莺', '清明']),
    ('夏 summer', ['荷', '薰风', '阴阴', '清和']),
    ('秋 autumn', ['西风', '黄花', '重阳', '登高', '梧桐', '芙蓉', '东篱', '桂', '露', '雁']),
    ('冬 winter', ['梅', '雪', '霜', '阳生']),
]
# words sorted by share within each season block
def _share(w, ch): return sum(1 for r in groups[ch] if w in r['text']) / len(groups[ch])
IMAGERY_GROUPS = [(g, sorted(ws, key=lambda w: -_share(w, ch))) for (g, ws), ch in zip(IMAGERY_GROUPS, '春夏秋冬')]
IMAGERY = [w for _, ws in IMAGERY_GROUPS for w in ws]
GROUP_OF = {w: g for g, ws in IMAGERY_GROUPS for w in ws}

def wilson(k, n, z=1.96):
    if n == 0: return (0, 0)
    p = k / n; d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (100 * (c - h), 100 * (c + h))

def table(words, emotion):
    rows = []
    if emotion:
        for label, variants in EMOTION_ROWS:
            row = []
            for g in cols:
                n = len(groups[g])
                k = sum(1 for r in groups[g] if any(v in r['text'] for v in variants))
                row.append((k, n))
            rows.append((label, row))
        row = []
        for g in cols:
            n = len(groups[g])
            k = sum(1 for r in groups[g] if any(w in r['text'] for w in EMOTION))
            row.append((k, n))
        rows.append(('任一情感词 (any)', row))
        return rows
    for w in words:
        row = []
        for g in cols:
            n = len(groups[g])
            k = sum(1 for r in groups[g] if w in r['text'])
            row.append((k, n))
        rows.append((w, row))
    return rows

cmap = LinearSegmentedColormap.from_list('seq', ['#F4F8FB', '#BBD3E6', '#6FA2C8', '#2F6EA3', '#123F6B'])

def draw(rows, title, fname, row_groups=None):
    # "any" row in its own panel with its own colour scale
    main = [r for r in rows if 'any' not in r[0]]; summ = [r for r in rows if 'any' in r[0]]
    panels = [main] + ([summ] if summ else [])
    fig, axes = plt.subplots(len(panels), 1, figsize=(7.2, 0.42 * len(rows) + 2.2),
                             gridspec_kw={'height_ratios': [len(p) + (0.2 if i == 0 else 0.6) for i, p in enumerate(panels)], 'hspace': 0.12})
    axes = np.atleast_1d(axes)
    for pi, (ax, prow) in enumerate(zip(axes, panels)):
        mat = np.array([[100 * k / n for k, n in row] for _, row in prow])
        vmax = max(5, mat.max())
        ax.imshow(mat, cmap=cmap, vmin=0, vmax=vmax, aspect='auto')
        ax.set_xticks(range(len(cols)))
        if pi == 0:
            ax.set_xticklabels([f"{labels[g]}\nn={len(groups[g]):,}" for g in cols], fontsize=9); ax.xaxis.tick_top()
        else:
            ax.set_xticklabels([])
        ax.set_yticks(range(len(prow))); ax.set_yticklabels([w for w, _ in prow], fontsize=10)
        for i in range(mat.shape[0]):
            for j in range(mat.shape[1]):
                v = mat[i, j]
                ax.text(j, i, f'{v:.1f}', ha='center', va='center', fontsize=8.5, color='white' if v > 0.55 * vmax else '#1B2A38')
        ax.axvline(len(cols) - 1.5, color='white', lw=4)
        ax.set_xticks(np.arange(-.5, len(cols), 1), minor=True); ax.set_yticks(np.arange(-.5, len(prow), 1), minor=True)
        ax.grid(which='minor', color='white', lw=1.5); ax.tick_params(which='both', length=0)
        for sp in ax.spines.values(): sp.set_visible(False)
        if row_groups and pi == 0:
            start = 0
            for gi, (gl, ng) in enumerate(row_groups):
                if gi > 0: ax.axhline(start - 0.5, color='white', lw=5)
                ax.annotate(gl, xy=(-0.13, start + (ng - 1) / 2), xycoords=('axes fraction', 'data'), ha='right', va='center',
                            fontsize=9, color='#555', annotation_clip=False)
                start += ng
    fh = fig.get_figheight()
    fig.subplots_adjust(left=0.27 if row_groups else 0.2, right=0.97, top=1 - 1.1 / fh, bottom=0.75 / fh)
    fig.savefig(os.path.join(out_dir, fname), dpi=200); plt.close(fig)

emo = table(None, True); img = table(IMAGERY, False)
draw(emo, '', 'fig2_emotion_heatmap.png')
draw(img, '', 'fig1_imagery_heatmap.png', row_groups=[(g, len(ws)) for g, ws in IMAGERY_GROUPS])

with open(os.path.join(out_dir, 'heatmap_table.csv'), 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.writer(f); w.writerow(['kind', 'group', 'word'] + [f'{g}_count' for g in cols] + [f'{g}_pct' for g in cols] + [f'{g}_CI95' for g in cols])
    for kind, rows in (('emotion', emo), ('imagery', img)):
        for word, row in rows:
            w.writerow([kind, GROUP_OF.get(word, '') if kind == 'imagery' else '', word] + [k for k, n in row] + [round(100 * k / n, 1) for k, n in row] +
                       ['%.1f-%.1f' % wilson(k, n) for k, n in row])
print('group sizes:', {g: len(groups[g]) for g in cols})
affected = sum(1 for r in data if any(x in r['text'] for x in FIXED)); print('poems containing a fixed phrase such as 伤春/悲秋 (counted, not removed):', affected)
print('\nEMOTION (% of poems; 95% interval in brackets)')
for word, row in emo:
    print(f'{word:10s}', '  '.join(f'{100*k/n:5.1f} [{wilson(k,n)[0]:.0f}-{wilson(k,n)[1]:.0f}]' for k, n in row))
print('\nIMAGERY')
for word, row in img:
    print(f'{word:6s}', '  '.join(f'{100*k/n:5.1f}' for k, n in row))

# poem length and emotion words per 1,000 characters
PUNCT = set('，。、；：？！“”‘’（）「」『』…— □')
rows = []
for g in cols:
    chars = sum(sum(1 for c in r['text'] if c not in PUNCT) for r in groups[g])
    n = len(groups[g])
    occ = sum(r['text'].count(w) for r in groups[g] for w in EMOTION)
    rows.append([g, n, chars, round(chars / n, 1), occ, round(occ / chars * 1000, 2)])
import pandas as pd
summ = pd.DataFrame(rows, columns=['group', 'poems', 'characters', 'mean_chars_per_poem', 'emotion_word_occurrences', 'emotion_occurrences_per1000chars'])
summ.to_csv(os.path.join(out_dir, 'length_and_emotion_rate.csv'), index=False, encoding='utf-8-sig')
print('\nPoem length and emotion-word occurrences per 1,000 characters')
print(summ.to_string(index=False))
