"""Second route to the same numbers: DuckDB SQL on the clean table, plus rules the table must obey."""
import csv, math
from pathlib import Path
import duckdb
R = Path(__file__).resolve().parent.parent
db = duckdb.connect()
db.execute(f"""create table s as select title, year::int y, try_cast(score as double) score, isekai, episodes::int ep,
    try_cast(return_gap as int) g, seasons_watched::int w from read_csv('{R}/data/clean/shows.csv', header=true, all_varchar=true)""")
q = lambda s: db.execute(s).fetchall()
rd = lambda n: list(csv.DictReader(open(R/'output'/n, encoding='utf-8')))
def estimate(where):
    """Kaplan-Meier in SQL: at each season, shows still waiting and shows that came back"""
    return q(f"""with t as (select unnest(range(4, 13)) t), r as (select t, count(*) filter (coalesce(g, w) >= t) n, count(*) filter (g = t) k
        from t, s where {where} group by t) select 100*(1-exp(sum(ln(1-k/n)))) from r where n > 0""")[0][0]
near = lambda a, b: abs(a-float(b)) < .0501
assert q("select count(*) from (select title, y from s group by all having count(*)>1)")[0][0] == 0
assert q("select count(*) from s where ep<8 or y not between 1990 and 2025 or w<4 or g>w or g<4")[0][0] == 0
got = {}
for r in rd('headline.csv'):
    f = f"isekai='{int(r['group'] == 'isekai')}'"
    n, k = got[r['group']] = q(f"select count(*), count(*) filter (g<=12) from s where {f}")[0]
    assert (n, k) == (int(r['shows']), int(r['returned'])) and near(estimate(f), r['pct']), r
for r in rd('by-score.csv'):
    lo, hi = {'under 6.5': (0, 6.5), '6.5 to 7': (6.5, 7), '7 to 7.5': (7, 7.5), '7.5 to 8': (7.5, 8), '8 or more': (8, 11)}[r['score']]
    f = f"score>={lo} and score<{hi}"
    assert near(estimate(f), r['all_pct']), r
    for g, w in (('1', 'isekai'), ('0', 'other')):
        n, k = q(f"select count(*), count(*) filter (g<=12) from s where isekai='{g}' and {f}")[0]
        assert (n, k) == (int(r[w+'_shows']), int(r[w+'_returned'])) and near(estimate(f"isekai='{g}' and {f}"), r[w+'_pct']), (r, g, n, k)
# Log-rank test: how often luck alone gives two waiting curves this far apart
rows = q("""with t as (select unnest(range(4, 13)) t) select count(*) filter (coalesce(g, w)>=t) n, count(*) filter (coalesce(g, w)>=t and isekai='1') n1,
    count(*) filter (g=t) k, count(*) filter (g=t and isekai='1') k1 from t, s group by t""")
o = sum(k1-k*n1/n for n, n1, k, k1 in rows); v = sum(k*(n1/n)*(1-n1/n)*(n-k)/(n-1) for n, n1, k, k1 in rows)
p = math.erfc(abs(o)/math.sqrt(2*v))
print('all checks passed.', got, '| chance of a gap this big by luck', round(p, 3))
open(R/'output/luck.csv', 'w').write(f'measure,value\nlog_rank_two_sided,{p:.4f}\n')
