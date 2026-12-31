# Will your isekai get a second season?

Is an isekai less likely to get a second season than other TV anime? No. In this count they came back more often, but the lead is small enough that the rules decide how sure you can be.

Live report: https://gmanthenoxus.github.io/#/analysis/isekai-seasons

## What I found

| Question | Isekai | Other TV anime |
| --- | --- | --- |
| Shows counted | 89 | 1,160 |
| Second season within three years | 21 (24%) | 163 (14%) |
| Same, after two years | 11% | 10% |

- The lead is 9.5 points, with a likely range of 0.6 to 18.8.
- Compared with shows of similar age, score and length it is 8.4 points, range -0.6 to 17.2. That could be luck.
- Fan score goes with a bigger gap: 5% under 6.5, 32% at 8 or more.
- With the fan sites' isekai tag instead of my list, the lead is 2.1 points.

## Sources

- [anime-offline-database](https://github.com/manami-project/anime-offline-database), release 2026-27, 4 July 2026, now archived. Open Database License 1.0 and Database Contents License 1.0.
- Wikipedia and Anime News Network pages for each isekai, used to check season dates.

## Reproduce it

```
pip install -r requirements.txt
bash src/01-fetch.sh                 # data/raw/anime.jsonl.zst, checked against its fingerprint
python3 src/02-clean.py              # data/clean/shows.csv, output/rows-kept.csv
python3 src/03-analyse.py            # every table in output/
python3 src/04-check.py              # recounts the main numbers in SQL
python3 src/05-site-data.py out.ts   # the website's data file
```

## Limits

- 89 isekai is a small group.
- Scores are from 2026. A good second season may have lifted the first one's score.
- What counts as isekai is a judgement. Every yes and no is in `data/hand/isekai.csv`.
- It shows what goes together, not what causes a renewal.

## Layout

- `SCOPE.md`: the question and rules, frozen before any result
- `docs/DATA-NOTES.md`: quirks, judgement calls, mistakes found
- `data/hand/`: the isekai list, shows left out, corrected matches, English titles
- `data/clean/`, `output/`: results
- `src/`: the steps, in order

## Licence

`data/` and `output/` come from anime-offline-database and are shared under the [Open Database License 1.0](https://opendatacommons.org/licenses/odbl/1-0/).
