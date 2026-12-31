# Data notes

## Rows
See `output/rows-kept.csv`. 10,891 TV entries become 2,546 first seasons. The first version stopped at 1,249.

## Judgement calls
- **Sequels are not labelled.** A later show counts when it is linked, on TV, and its name opens the same way. 46 shows have a correction, made by Claude, in `data/hand/returns.csv`: spin-offs, recaps, duplicate entries, sequels under a new name.
- **Isekai.** 286 of the shows carry the tag. Claude, an AI, sorted them one title at a time, and 157 meet the scope's definition. Alice SOS has no tag but does fit, so it was added. Time travel alone, afterlives and ordinary online games are out. 40 of the 158 are close calls, marked `sure = no` and tested in `output/fragile.csv`.
- **Shows with less than three years.** `seasons_watched` says how many seasons of data a show has, up to spring 2026. Shows drop out of the count when that runs out.
- **Older kids' shows** often rolled straight into a new title after a year, such as Digimon Adventure 02. That starts a year after the first season, so it counts.
- **Same name, new cast** (Battle Spirits, Jewelpet, Yuusha) doesn't count as a second season.
- **Remakes** and follow-ups to older TV shows are not first seasons, so they are out.
- **Not Japanese.** Chinese, Korean and American shows that the tags missed are listed in `data/hand/dropped.csv`.
- **Short second seasons** (10 minutes or more) count, so Dagashi Kashi came back.

## Mistakes found and fixed
- Second seasons with no episode length were being skipped. Skip to Loafer was one.
- Kyo Kara Maoh! ran for 78 episodes in one go. The database lists the second half as a season, so it looked like a return. It isn't.
- El-Hazard: The Alternative World follows the video series, not The Wanderers. It isn't a return.
- Looking up the extra isekai took out Pluster World, Kiba, Himiko-den, Super Doll Licca-chan and Chillin' in Another World with Level 2 Super Cheat Powers. None has someone from our world moving to another.
- Re:Zero's re-edited first season is matched before its real second season. Both are past the three-year cut, so no figure changes.

## Checks
- All 158 isekai were looked up in a second source on 31 December 2026: English Wikipedia for most, Anime News Network or MyAnimeList for the rest. Season dates that disagreed are in the list above.
- The other 2,388 were checked by reading the matches, not looked up one by one. A missed second season there would shrink the lead.
- `src/04-check.py` rebuilds the estimates and the score table in SQL. A log-rank test on the two waiting curves gives 0.018.

## Different from the scope
- The list was extended after the first result. See the end of `SCOPE.md`.
- The scope said a gap under roughly 10 points could be chance. The lead is 7.7, so the report calls it a lead and not a proven one.
