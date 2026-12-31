# Will your isekai get a second season?

Is an isekai less likely to get a second season than other TV anime? No. In this count they came back more often, but the lead is small enough that the rules decide how sure you can be.

Live report: https://gmanthenoxus.github.io/#/analysis/isekai-seasons

## Who did what

Moses picked the question and signed off the rules in `SCOPE.md`. Claude, an AI, sorted the isekai list, looked each one up in a second source, corrected the season matches and wrote the scripts.

## What the count found

| Question | Isekai | Other TV anime |
| --- | --- | --- |
| Shows counted, 1990 to spring 2025 | 158 | 2,388 |
| Second season within three years | 20% | 13% |
| Same, after two years | 11% | 10% |

- The lead is 7.7 points, with a likely range of 0.2 to 15.5.
- Compared with shows of similar age, score and length it is 6.3 points, range -0.9 to 14.1. That could be luck.
- Fan score goes with a bigger gap: 7% under 6.5, 31% at 8 or more.
- The first version of this list had 89 isekai, from 2010 to spring 2023. There the lead was 9.5 points, range 0.9 to 17.9.
- Newer shows haven't had three years yet. They count for the time they have had (Kaplan-Meier estimate).

## Sources

- [anime-offline-database](https://github.com/manami-project/anime-offline-database), release 2026-27, 4 July 2026, now archived. Open Database License 1.0 and Database Contents License 1.0.
- Wikipedia, Anime News Network and MyAnimeList pages for each isekai, used to check season dates.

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

- 158 isekai is still a small group, and 28 of them came back.
- The list was extended after the first result was known.
- Scores are from 2026. A good second season may have lifted the first one's score.
- What counts as isekai is a judgement. Every yes and no is in `data/hand/isekai.csv`.
- It shows what goes together, not what causes a renewal.

## Layout

- `SCOPE.md`: the question and rules, frozen before any result, with the later change at the end
- `docs/DATA-NOTES.md`: quirks, judgement calls, mistakes found
- `data/hand/`: the isekai list, shows left out, corrected matches, English titles
- `data/clean/`, `output/`: results
- `src/`: the steps, in order

## Licence

`data/` and `output/` come from anime-offline-database and are shared under the [Open Database License 1.0](https://opendatacommons.org/licenses/odbl/1-0/).
