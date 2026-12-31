# Data notes

## Rows
See `output/rows-kept.csv`. 10,891 TV entries become 1,249 first seasons.

## Judgement calls
- **Sequels are not labelled.** A later show counts when it is linked, on TV, and its name opens the same way. 15 shows have a hand correction in `data/hand/returns.csv`: spin-offs, recaps, duplicate entries, sequels under a new name.
- **Isekai.** 157 of the shows carry the tag. 89 meet the scope's definition. Time travel alone, afterlives and ordinary online games are out. 18 or so close calls are marked `sure = no` and tested in `output/fragile.csv`.
- **Remakes** and follow-ups to older TV shows are not first seasons, so they are out.
- **Not Japanese.** Chinese, Korean and American shows that the tags missed are listed in `data/hand/dropped.csv`.
- **Short second seasons** (10 minutes or more) count, so Dagashi Kashi came back.

## Mistakes found and fixed
- Second seasons with no episode length were being skipped. Skip to Loafer was one.
- Re:Zero's re-edited first season is matched before its real second season. Both are past the three-year cut, so no figure changes.

## Checks
- All 89 isekai were looked up in a second source on 31 December 2026: Wikipedia for 88, Anime News Network for LBX Girls. No second-season date disagreed.
- The other 1,160 were checked by reading the matches, not looked up one by one. A missed second season there would shrink the lead.
- `src/04-check.py` recounts the headline and score tables in SQL. Fisher's exact test on the headline gives 0.019.

## Different from the scope
- The scope said about 85 isekai and 1,300 shows. The final counts are 89 and 1,249.
- The scope said a gap under roughly 10 points could be chance. The lead is 9.5, so the report calls it a lead and not a proven one.
