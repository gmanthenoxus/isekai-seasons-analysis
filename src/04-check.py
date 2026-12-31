"""Second route to the same numbers: DuckDB SQL on the clean table, plus rules the table must obey.
"""
import csv, json, math
from pathlib import Path
import duckdb
R = Path(__file__).resolve().parent.parent
db = duckdb.connect(); db.execute(f"create table s as select * from read_csv('{R}/data/clean/shows.csv', header=true, all_varchar=true)")
q = lambda s: db.execute(s).fetchall()
got = {r[0]: r[1:] for r in q("select isekai, count(*), count(*) filter (try_cast(return_gap as int) between 4 and 12) from s group by 1")}
want = {r['group']: (int(r['shows']), int(r['returned'])) for r in csv.DictReader(open(R/'output/headline.csv'))}
assert got['1'] == want['isekai'] and got['0'] == want['other'], (got, want)
assert q("select count(*) from (select title, year from s group by all having count(*)>1)")[0][0] == 0
assert q("select count(*) from s where try_cast(episodes as int)<8 or year::int not between 2010 and 2023")[0][0] == 0
for r in csv.DictReader(open(R/'output/by-score.csv')):
    lo, hi = {'under 6.5': (0, 6.5), '6.5 to 7': (6.5, 7), '7 to 7.5': (7, 7.5), '7.5 to 8': (7.5, 8), '8 or more': (8, 11)}[r['score']]
    for g in '10':
        n, k = q(f"select count(*), count(*) filter (try_cast(return_gap as int)<=12) from s where isekai='{g}' and score::double>={lo} and score::double<{hi}")[0]
        w = 'isekai' if g == '1' else 'other'; assert (n, k) == (int(r[w+'_shows']), int(r[w+'_returned'])), (r, g, n, k)
(a, b), (c, d) = got['1'], got['0']   # shows, returned
# Fisher's exact test: how often luck alone gives a gap at least this unlikely
N, K = a+c, b+d; pr = lambda x: math.comb(K, x)*math.comb(N-K, a-x)/math.comb(N, a)
p = sum(pr(x) for x in range(0, min(a, K)+1) if pr(x) <= pr(b)*(1+1e-9))
print('all checks passed. isekai', b, 'of', a, '| other', d, 'of', c, '| chance of a gap this big by luck', round(p, 3))
open(R/'output/luck.csv', 'w').write(f'measure,value\nfisher_exact_two_sided,{p:.4f}\n')
