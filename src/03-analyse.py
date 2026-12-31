"""How often shows come back, isekai against the rest. Standard library only.

Newer shows haven't had three full years yet, so every rate here is a Kaplan-Meier estimate: each season counts
the shows still waiting at that point, and a show drops out of the count when the data runs out."""
import collections as C, csv, math, random
from pathlib import Path
R = Path(__file__).resolve().parent.parent
D = list(csv.DictReader(open(R/'data/clean/shows.csv', encoding='utf-8')))
for d in D:
    d['g'] = int(d['return_gap']) if d['return_gap'] else None
    d['sp'] = int(d['split_gap']) if d['split_gap'] else None
    d['i'] = d['isekai'] == '1'; d['s'] = float(d['score']) if d['score'] else None
    d['y'] = int(d['year']); d['q'] = d['y']*4+['winter', 'spring', 'summer', 'fall'].index(d['season'])
    d['w'] = int(d['seasons_watched']); d['long'] = int(d['episodes']) > 16
YEARS3, YEARS4 = 12, 16
gap = lambda d: d['g']
split = lambda d: 4 if d['sp'] is not None else d['g']
def curve(L, f=gap, end=YEARS3):
    """[(season, share back by then, Greenwood sum)]"""
    back, gone = C.Counter(), C.Counter()
    for d in L:
        g = f(d)
        if g is not None: back[g] += 1
        else: gone[d['w']] += 1
    n, s, v, out = len(L), 1.0, 0.0, []
    for t in range(4, end+1):
        n -= sum(gone[k] for k in (range(4) if t == 4 else [t-1]))
        k = back[t]
        if n: s *= 1-k/n; v += k/(n*(n-k)) if n > k else 0
        out.append((t, 1-s, v)); n -= k
    return out
def rate(L, f=gap, end=YEARS3): return curve(L, f, end)[-1][1] if L else float('nan')
def limits(L, f=gap, end=YEARS3):
    """95% range on the log-log scale, which keeps it between 0 and 1"""
    _, r, v = curve(L, f, end)[-1]
    if r in (0, 1): return r, r
    s = 1-r; h = 1.96*math.sqrt(v)/abs(math.log(s)); return 1-s**math.exp(-h), 1-s**math.exp(h)
def level(I, O, key):
    """Rate among the others if they had the same mix of `key` as the isekai."""
    g = C.defaultdict(list)
    for d in O: g[key(d)].append(d)
    use = [d for d in I if g[key(d)]]; n = C.Counter(map(key, use))
    return rate(use), sum(rate(g[k])*m for k, m in n.items())/len(use), len(use)
era = lambda d: min(d['y'], 2024)//5
band = lambda d: None if d['s'] is None else 'under 6.5' if d['s'] < 6.5 else '6.5 to 7' if d['s'] < 7 else '7 to 7.5' if d['s'] < 7.5 else '7.5 to 8' if d['s'] < 8 else '8 or more'
B = ['under 6.5', '6.5 to 7', '7 to 7.5', '7.5 to 8', '8 or more']
def boot(I, O, stat, n=1000):
    r = random.Random(1); v = sorted(stat(r.choices(I, k=len(I)), r.choices(O, k=len(O))) for _ in range(n)); return v[int(.025*n)], v[int(.975*n)]
def out(n, rows):
    with open(R/'output'/n, 'w', newline='', encoding='utf-8') as f: w = csv.DictWriter(f, rows[0]); w.writeheader(); w.writerows(rows)
    print('\n'+n); [print('  ', *r.values()) for r in rows]
p = lambda x: round(100*x, 1)
back = lambda L, end=YEARS3: sum(d['g'] is not None and d['g'] <= end for d in L)
I, O = [d for d in D if d['i']], [d for d in D if not d['i']]
out('headline.csv', [dict(group=n, shows=len(L), returned=back(L), pct=p(rate(L)), low=p(limits(L)[0]), high=p(limits(L)[1])) for n, L in (('isekai', I), ('other', O))])
rows = []
for n, key in (('as counted', None), ('same premiere years', era), ('same years and score', lambda d: (era(d), band(d))), ('same years, score and length', lambda d: (era(d), band(d), d['long']))):
    st = (lambda a, b: rate(a)-rate(b)) if key is None else lambda a, b, key=key: (lambda t: t[0]-t[1])(level(a, b, key))
    x, y, m = (rate(I), rate(O), len(I)) if key is None else level(I, O, key)
    a, b = boot(I, O, st); rows.append(dict(comparison=n, isekai_used=m, isekai_pct=p(x), other_pct=p(y), gap_points=p(x-y), low=p(a), high=p(b)))
out('level.csv', rows)
def pair(name, key, val, pick):
    x, y = [d for d in I if pick(d)], [d for d in O if pick(d)]
    return {name: val, 'isekai_shows': len(x), 'isekai_returned': back(x), 'isekai_pct': p(rate(x)), 'other_shows': len(y), 'other_returned': back(y), 'other_pct': p(rate(y)), 'all_shows': len(x+y), 'all_pct': p(rate(x+y)), 'all_low': p(limits(x+y)[0]), 'all_high': p(limits(x+y)[1])}
out('by-score.csv', [pair('score', 0, b, lambda d, b=b: band(d) == b) for b in B])
out('by-era.csv', [pair('years', 0, n, lambda d, a=a, b=b: a <= d['y'] <= b) for n, a, b in (('1990 to 1999', 1990, 1999), ('2000 to 2009', 2000, 2009), ('2010 to 2018', 2010, 2018), ('2019 to spring 2025', 2019, 2025))])
out('by-wait.csv', [dict(seasons_after=t, isekai_pct=p(x), other_pct=p(y), isekai_returned=back(I, t)) for (t, x, _), (_, y, _) in zip(curve(I), curve(O))])
T = []
def test(n, a, b, f=gap, end=YEARS3):
    lo, hi = boot(a, b, lambda x, y: rate(x, f, end)-rate(y, f, end))
    T.append(dict(choice=n, isekai_shows=len(a), isekai_pct=p(rate(a, f, end)), other_shows=len(b), other_pct=p(rate(b, f, end)), gap_points=p(rate(a, f, end)-rate(b, f, end)), low=p(lo), high=p(hi)))
first = lambda d: 2010*4 <= d['q'] <= 2023*4+1
test('main rules', I, O)
test('split seasons count as returns', I, O, split)
test('game worlds are not isekai', [d for d in I if d['game_world'] != '1'], O+[d for d in I if d['game_world'] == '1'])
test('four years instead of three', I, O, gap, YEARS4)
test('borderline titles left out', [d for d in I if d['borderline'] != '1'], [d for d in O if d['borderline'] != '1'])
test('site tag instead of this list', [d for d in D if d['tagged'] == '1'], [d for d in D if d['tagged'] != '1'])
test('first list, 2010 to spring 2023', [d for d in I if first(d)], [d for d in O if first(d)])
out('fragile.csv', T)
