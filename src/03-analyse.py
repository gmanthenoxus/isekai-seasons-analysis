"""Counts first, then the same comparison with premiere year, score and length held level. Standard library only."""
import collections as C, csv, math, random
from pathlib import Path
R = Path(__file__).resolve().parent.parent
D = list(csv.DictReader(open(R/'data/clean/shows.csv', encoding='utf-8')))
for d in D:
    d['g'] = int(d['return_gap']) if d['return_gap'] else None
    d['sp'] = int(d['split_gap']) if d['split_gap'] else None
    d['i'] = d['isekai'] == '1'; d['s'] = float(d['score']) if d['score'] else None
    d['y'] = int(d['year']); d['q'] = d['y']*4+['winter', 'spring', 'summer', 'fall'].index(d['season'])
    d['ret'] = d['g'] is not None and d['g'] <= 12
    d['long'] = int(d['episodes']) > 16
def rate(L, f=lambda d: d['ret']): return sum(map(f, L))/len(L) if L else float('nan')
def wilson(k, n):
    p, z = k/n, 1.96; c = (p+z*z/2/n)/(1+z*z/n); h = z*math.sqrt(p*(1-p)/n+z*z/4/n/n)/(1+z*z/n); return c-h, c+h
def level(I, O, key, f=lambda d: d['ret']):
    """Rate among the others if they had the same mix of `key` as the isekai."""
    g = C.defaultdict(list)
    for d in O: g[key(d)].append(d)
    use = [d for d in I if g[key(d)]]
    return rate(use, f), sum(rate(g[key(d)], f) for d in use)/len(use), len(use)
era = lambda d: (d['y']-2010)//3
band = lambda d: None if d['s'] is None else 'under 6.5' if d['s'] < 6.5 else '6.5 to 7' if d['s'] < 7 else '7 to 7.5' if d['s'] < 7.5 else '7.5 to 8' if d['s'] < 8 else '8 or more'
B = ['under 6.5', '6.5 to 7', '7 to 7.5', '7.5 to 8', '8 or more']
def boot(I, O, stat, n=1000):
    r = random.Random(1); v = sorted(stat([r.choice(I) for _ in I], [r.choice(O) for _ in O]) for _ in range(n)); return v[int(.025*n)], v[int(.975*n)]
def out(n, rows):
    with open(R/'output'/n, 'w', newline='', encoding='utf-8') as f: w = csv.DictWriter(f, rows[0]); w.writeheader(); w.writerows(rows)
    print('\n'+n); [print('  ', *r.values()) for r in rows]
p = lambda x: round(100*x, 1)
I, O = [d for d in D if d['i']], [d for d in D if not d['i']]
rows = []
for n, L in (('isekai', I), ('other', O)):
    k = sum(d['ret'] for d in L); a, b = wilson(k, len(L)); rows.append(dict(group=n, shows=len(L), returned=k, pct=p(k/len(L)), low=p(a), high=p(b)))
out('headline.csv', rows)
raw = lambda a, b: rate(a)-rate(b)
rows = []
for n, key in (('as counted', None), ('same premiere years', era), ('same years and score', lambda d: (era(d)//2, band(d))), ('same years, score and length', lambda d: (era(d)//2, band(d), d['long']))):
    st = raw if key is None else lambda a, b, key=key: (lambda t: t[0]-t[1])(level(a, b, key))
    x, y, m = (rate(I), rate(O), len(I)) if key is None else level(I, O, key)
    a, b = boot(I, O, st, 1000); rows.append(dict(comparison=n, isekai_used=m, isekai_pct=p(x), other_pct=p(y), gap_points=p(x-y), low=p(a), high=p(b)))
out('level.csv', rows)
out('by-score.csv', [dict(score=b, isekai_shows=len(x), isekai_returned=sum(d['ret'] for d in x), isekai_pct=p(rate(x)), other_shows=len(y), other_returned=sum(d['ret'] for d in y), other_pct=p(rate(y)), all_shows=len(x+y), all_pct=p(rate(x+y)), all_low=p(wilson(sum(d['ret'] for d in x+y), len(x+y))[0]), all_high=p(wilson(sum(d['ret'] for d in x+y), len(x+y))[1])) for b in B for x, y in [([d for d in I if band(d) == b], [d for d in O if band(d) == b])]])
out('by-era.csv', [dict(years=n, isekai_shows=len(x), isekai_returned=sum(d['ret'] for d in x), isekai_pct=p(rate(x)), other_shows=len(y), other_returned=sum(d['ret'] for d in y), other_pct=p(rate(y))) for n, a, b in (('2010 to 2014', 2010, 2014), ('2015 to 2018', 2015, 2018), ('2019 to spring 2023', 2019, 2023)) for x, y in [([d for d in I if a <= d['y'] <= b], [d for d in O if a <= d['y'] <= b])]])
out('by-wait.csv', [dict(seasons_after=w, isekai_pct=p(rate(I, lambda d: d['g'] is not None and d['g'] <= w)), other_pct=p(rate(O, lambda d: d['g'] is not None and d['g'] <= w))) for w in range(4, 13)])
early = 2022*4+1
def any4(d): return d['g'] is not None and d['g'] <= 16
T = []
def test(n, a, b, f=lambda d: d['ret']):
    lo, hi = boot(a, b, lambda x, y: rate(x, f)-rate(y, f))
    T.append(dict(choice=n, isekai_shows=len(a), isekai_pct=p(rate(a, f)), other_shows=len(b), other_pct=p(rate(b, f)), gap_points=p(rate(a, f)-rate(b, f)), low=p(lo), high=p(hi)))
test('as frozen', I, O)
test('split seasons count as returns', I, O, lambda d: d['ret'] or d['sp'] is not None)
test('game worlds are not isekai', [d for d in I if d['game_world'] != '1'], O+[d for d in I if d['game_world'] == '1'])
test('four-year window, premieres to spring 2022', [d for d in I if d['q'] <= early], [d for d in O if d['q'] <= early], any4)
test('borderline titles left out', [d for d in I if d['borderline'] != '1'], [d for d in O if d['borderline'] != '1'])
test('site tag instead of my list', [d for d in D if d['tagged'] == '1'], [d for d in D if d['tagged'] != '1'])
out('fragile.csv', T)
g = C.defaultdict(list)
for d in D:
    if d['s'] is not None: g[(d['i'], band(d), 'long' if d['long'] else 'short')].append(d)
out('similar.csv', [dict(isekai=int(k[0]), score=k[1], length=k[2], shows=len(v), returned=sum(d['ret'] for d in v)) for k, v in sorted(g.items(), key=lambda x: (x[0][0], B.index(x[0][1]), x[0][2]))])
