"""Writes the website's data file from output/ and data/clean/. Usage: python3 src/05-site-data.py <file.ts>"""
import collections as C, csv, json, sys
from pathlib import Path
R = Path(__file__).resolve().parent.parent
rd = lambda p: list(csv.DictReader(open(R/p, encoding='utf-8')))
num = lambda d: {k: (float(v) if v.replace('.', '', 1).replace('-', '', 1).isdigit() else v) for k, v in d.items()}
O = lambda n: [num(r) for r in rd('output/'+n)]
en = {(r['title'], r['year']): r['english'] for r in rd('data/hand/english.csv')}
S = rd('data/clean/shows.csv')
B = ['under 6.5', '6.5 to 7', '7 to 7.5', '7.5 to 8', '8 or more']
band = lambda s: None if not s else B[sum(float(s) >= x for x in (6.5, 7, 7.5, 8))]
era = lambda y: '1990 to 1999' if y < 2000 else '2000 to 2009' if y < 2010 else '2010 to 2018' if y < 2019 else '2019 to 2023'
cells = C.Counter(); back = C.Counter()
for d in S:
    b = band(d['score'])
    if b is None or int(d['seasons_watched']) < 12: continue   # the show builder counts only shows that have had all three years
    k = (int(d['isekai']), b, era(int(d['year']))); cells[k] += 1; back[k] += bool(d['return_gap'] and int(d['return_gap']) <= 12)
shelf = []
for d in S:
    if d['isekai'] == '1':
        g = int(d['return_gap']) if d['return_gap'] else None
        shelf.append(dict(name=en[(d['title'], d['year'])], year=int(d['year']), back='yes' if g and g <= 12 else 'later' if g else 'waiting' if int(d['seasons_watched']) < 12 else 'split' if d['split_gap'] else 'no'))
shelf.sort(key=lambda s: (s['year'], s['name']))
data = dict(headline=O('headline.csv'), level=O('level.csv'), byScore=O('by-score.csv'), byWait=O('by-wait.csv'), byEra=O('by-era.csv'), fragile=O('fragile.csv'),
    similar=[dict(isekai=bool(k[0]), score=k[1], years=k[2], shows=cells[k], returned=back[k]) for k in sorted(cells)], shelf=shelf)
body = '\n'.join(f'export const {k} = {json.dumps(v, ensure_ascii=False, indent=2)}\n' for k, v in data.items())
Path(sys.argv[1]).write_text('// Written by src/05-site-data.py in the isekai-seasons-analysis repo. Do not edit by hand.\n\n'+body, encoding='utf-8')
