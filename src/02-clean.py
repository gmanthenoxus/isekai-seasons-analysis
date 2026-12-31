"""Turns the raw database into one row per first season. Hand decisions live in data/hand/."""
import collections as C, csv, json, re, sys
from pathlib import Path
import zstandard
R = Path(__file__).resolve().parent.parent
raw = zstandard.ZstdDecompressor().stream_reader(open(R/'data/raw/anime.jsonl.zst', 'rb')).read().decode()
A = [r for r in map(json.loads, filter(str.strip, raw.splitlines())) if 'title' in r]
idx = {s: i for i, a in enumerate(A) for s in a['sources']}
rel = C.defaultdict(set)
for i, a in enumerate(A):
    for u in a.get('relatedAnime', []):
        j = idx.get(u)
        if j is not None and j != i: rel[i].add(j); rel[j].add(i)
S = {'WINTER': 0, 'SPRING': 1, 'SUMMER': 2, 'FALL': 3}
def start(i):
    s = A[i]['animeSeason']; y = s.get('year')
    return y*4+S[s['season']] if y and s['season'] in S else None
def secs(i): return (A[i].get('duration') or {}).get('value')
def norm(x): return re.sub(r'[^a-z0-9\u3040-\u9fff]+', ' ', x.lower()).strip()
def names(i): return {n for n in map(norm, [A[i]['title']]+A[i]['synonyms']) if len(n) >= 3}
def same(i, j):
    for x in names(i):
        for y in names(j):
            if len(x) >= 4 and y.startswith(x): return True
            p = 0
            for a, b in zip(x, y):
                if a != b: break
                p += 1
            if p >= 10 and p >= .6*min(len(x), len(y)): return True
    return False
def links(i): return [j for j in rel[i] if A[j]['type'] == 'TV' and start(j) and A[j]['status'] != 'UPCOMING' and (secs(j) or 1440) >= 600]
def chain(i, sign):
    seen, q, out = {i}, [i], set()
    while q:
        for j in links(q.pop()):
            if j not in seen and (same(i, j) or same(j, i)):
                seen.add(j); q.append(j)
                if sign*(start(j)-start(i)) > 0: out.add(j)
    return sorted(out, key=start)
def read(n): return list(csv.DictReader(open(R/'data/hand'/n, encoding='utf-8')))
key = lambda i: (A[i]['title'], str(A[i]['animeSeason'].get('year')))
drop = {(r['title'], r['year']) for r in read('dropped.csv')}
isk = {(r['title'], r['year']): r for r in read('isekai.csv')}
fix = {(r['title'], r['year']): r for r in read('returns.csv')}
steps = []
def step(n, L): steps.append((n, len(L))); return L
L = step('TV entries', [i for i in range(len(A)) if A[i]['type'] == 'TV'])
LAST = 2026*4+1   # spring 2026, the last full season in the data
L = step('premiered winter 1990 to spring 2025', [i for i in L if start(i) and 1990*4 <= start(i) <= 2025*4+1])
L = step('15 minutes or more, 8 or more episodes', [i for i in L if (secs(i) or 0) >= 900 and (A[i]['episodes'] or 0) >= 8])
NJ = {'chinese animation', 'korean animation', 'chinese production', 'korean production'}
L = step('on MyAnimeList, not tagged Chinese or Korean', [i for i in L if any('myanimelist' in s for s in A[i]['sources']) and not NJ & set(A[i]['tags'])])
L = step('no earlier TV season', [i for i in L if not chain(i, -1)])
L = step('after hand removals (dropped.csv)', [i for i in L if key(i) not in drop])
used = set(); rows = []
for i in L:
    k = key(i); seqs = [(start(j)-start(i), A[j]['title']) for j in chain(i, 1)]
    if k in fix:
        used.add(k); no = [x for x in fix[k]['not_a_return'].split('|') if x]
        seqs = [s for s in seqs if not any(s[1] == n for n in no)]
        if fix[k]['add_gap']: seqs.append((int(fix[k]['add_gap']), fix[k]['add_title'])); seqs.sort()
    full = [s for s in seqs if s[0] >= 4 and start(i)+s[0] <= LAST]
    h = isk.get(k); sc = (A[i].get('score') or {}).get('median')
    rows.append(dict(title=k[0], year=k[1], season=A[i]['animeSeason']['season'].lower(), episodes=A[i]['episodes'],
        score='' if sc is None else round(sc, 2), tagged=int('isekai' in A[i]['tags']), isekai=int(bool(h) and h['verdict'] == 'yes'),
        borderline=int(bool(h) and h['sure'] == 'no'), game_world=int(bool(h) and h['game'] == 'yes'),
        split_gap=next((s[0] for s in seqs if s[0] < 4), ''), return_gap=full[0][0] if full else '', return_title=full[0][1] if full else '', seasons_watched=LAST-start(i)))
miss = [k for k in list(isk)+list(fix) if k not in {key(i) for i in L}]
if miss: sys.exit(f'hand rows that match no show: {miss}')
rows.sort(key=lambda r: (r['title'], r['year']))
with open(R/'data/clean/shows.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.DictWriter(f, rows[0]); w.writeheader(); w.writerows(rows)
with open(R/'output/rows-kept.csv', 'w', newline='') as f:
    w = csv.writer(f); w.writerow(['step', 'rows']); w.writerows(steps)
for s in steps: print(*s)
