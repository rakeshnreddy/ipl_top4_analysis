# Playoff Pulse

League tables and season odds: T20 cricket leagues (IPL first), the ICC World Test Championship, European football leagues from the Premier League to the Süper Lig, the Champions League, Europa League and Conference League, MLS and the NWSL, the NFL, NBA, WNBA, NHL and MLB, Australia's A-League Men and Women, NBL and WNBL, and Formula 1. The React/Vite frontend serves checked-in season JSON and social PNG assets from `frontend/ipl-analyzer-frontend/public`. A separate `/cricket/` section discovers covered cricket matches through a free source.

Season data generation happens ahead of the frontend build. Live Cricket uses the keyless SportScore API by default; an optional coordinated Worker service supports additional authorized feeds. See the [implementation and verification notes](docs/live-cricket-implementation.md), [service setup](services/live-cricket/README.md), and [future sports roadmap](docs/designs/live-sports-roadmap.md). The notes distinguish dated local verification from release and deployment evidence. See [revenue readiness](docs/revenue-readiness.md) for the integrated trust pages and default-off advertising prerequisites.

## What The Site Shows

The site root is a landing page with a real title-race feature, selected races across sports, every league by sport and an explanation of the models. The all-sports hub at `/leagues/` (with legacy `/?view=hub` compatibility) has search, sport and season-state filters, headline odds (title favourite, relegation risk, playoff bubble) and completed-season context. Normal league links use the canonical `/league/<id>/` address; legacy `/?league=<id>` links still open the same interactive league. Light and dark themes follow the system, and the header's theme button saves a choice. See [DESIGN.md](DESIGN.md) and the [redesign analysis and production evidence](docs/site-analysis.md).

Cricket pages, during the league stage:

- Qualification probabilities in each league's own format (Top 4 and Top 2 for the IPL, Top 3 and Top 1 for the WPL).
- Current standings, remaining fixtures (in the reader's time zone), and selected-team paths.
- The biggest riser and faller since the previous update.
- Before the first result: the opening match and the number of playoff places.

Once the league stage is complete (no fixtures left and every team has played its full schedule):

- Final standings ranked by points, then NRR.
- Playoff results, champion and a season recap.
- Each team's season outcome and playoff journey.

Hash deep links: `#team=RCB`, `#standings`, `#top4`, `#playoffs`, and `#deep-dive`.

Social posting tools live on a separate page, `/share.html` (Share kit): the latest Reels slides, copy-ready captions, and a race PNG export. Old `#reels` links redirect there. The page is `noindex`.

## Data Rules

- T20 cricket qualification odds use exact enumeration when eligible and Monte Carlo for larger schedules, groups and bonus points. Cricket playoff fixtures are excluded from league-stage qualification math. The World Test Championship has its own Test rating model and exact clinch checks ([below](#world-test-championship)). Other sports use the rating models and simulations documented below.
- The default `--source auto` selects CricketData for configured in-season cricket leagues and Cricsheet otherwise. NRR is display-only when CricketData provides it and is not used in probability math.
- Completed seasons are rebuilt from Cricsheet (`--source cricsheet`): results, playoffs, and NRR computed from ball-by-ball data.
- Cricsheet data is licensed ODC-By 1.0. Keep the source and licence credit visible on the site.
- Do not add Cricbuzz or scraping fallback paths to production automation.

Canonical generated files:

- `frontend/ipl-analyzer-frontend/public/data/ipl-2026.json`
- `frontend/ipl-analyzer-frontend/public/social/instagram-carousel/manifest.json`
- `frontend/ipl-analyzer-frontend/public/social/instagram-carousel/latest-overview.png`
- `frontend/ipl-analyzer-frontend/public/social/instagram-carousel/<YYYY-MM-DD>/slide-*.png` (only the newest dated folder is kept)

## Leagues

Each competition season has a config in `leagues/<id>.json`: teams (names, short names, aliases, colours), games per team, the points system (`points`: win, no result, tie, optional bonus points: `bonusRunRateRatio` for the SA20's winner bonus, or `bonusRuns` and `bonusChaseRunRateRatio` for the women's Super Smash, where either side earns one for 150 runs, scaled to its overs in a shortened match, or for chasing at more than 1.25 times the first innings' rate), qualification tiers (for example Top 4 and Top 2, or Top 3 and Top 1 for the WPL and The Hundred), playoff stage labels (used only when Cricsheet repeats a stage name), playoff losses that are not exits (such as the IPL's Qualifier 1), and data sources. `gender` filters mixed archives and `nrrBallsPerUnit` sets the NRR scale. A tier can have a `shortLabel` for phones.

Leagues played in groups (the T20 Blast) list them under `groups` (name and team keys). Teams are ranked within their group, then seeded across groups: group winners first, then the second-placed teams, and so on, each ordered by points and NRR. A tier of size N is the top N seeds, so "the top two in each of three groups plus the two best thirds" is size 8, and the Blast's quarter-final draw (seed 1 v 8, 2 v 7, ...) follows from the seeds. The page shows one table per group. Group stages are always simulated (Monte Carlo), since the exact solver ranks one table. `deductions` takes points off a team (a sanction), and `targets` supplies the revised target and overs of a shortened match when its Cricsheet file has none, which NRR needs (the 2026 Blast files have no targets). Both are season-specific and are not rolled forward.

Configured seasons, each checked against its official table:

| Id | League | Source |
| --- | --- | --- |
| `ipl-2026` | Indian Premier League 2026 | CricketData in season, Cricsheet once complete |
| `ipl-2027` | Indian Premier League 2027 (tentative 10 Mar - 30 May 2027: the BCCI is weighing 10 Mar - 15 May against the earlier 14 Mar - 30 May plan; 74 matches) | CricketData in season, Cricsheet once complete |
| `wpl-2026` | Women's Premier League 2026 | Cricsheet |
| `wpl-2027` | Women's Premier League 2027 (14 Jan - 7 Feb 2027, announced by the BCCI) | CricketData in season, Cricsheet once complete |
| `psl-2026` | Pakistan Super League 2026 | Cricsheet, plus one abandoned match in `extraResults` |
| `psl-2027` | Pakistan Super League 2027 (tentative 19 Mar - 2 May 2027, reported but not yet announced by the PCB) | CricketData in season, Cricsheet once complete |
| `bbl-2025-26` | Big Bash League 2025-26 | Cricsheet |
| `bbl-2026-27` | Big Bash League 2026-27 (12 Dec 2026 - 26 Jan 2027) | CricketData in season, Cricsheet once complete |
| `mlc-2026` | Major League Cricket 2026 | Cricsheet |
| `sa20-2025-26` | SA20 2026 (4 points a win, bonus point at 1.25x the loser's run rate) | Cricsheet, plus three abandoned matches |
| `sa20-2026-27` | SA20 2027 (17 Jan - 21 Feb 2027) | CricketData in season, Cricsheet once complete |
| `ilt-2025-26` | International League T20 2025-26 | Cricsheet |
| `ilt-2026-27` | International League T20 season 5 (22 Nov - 20 Dec 2026; labelled 2026) | CricketData in season, Cricsheet once complete |
| `hundred-men-2026` | The Hundred 2026, men (4 points a win, NRR per 5-ball set) | Cricsheet, filtered by gender |
| `hundred-women-2026` | The Hundred 2026, women | Cricsheet, plus one abandoned match |
| `cpl-2026` | Caribbean Premier League 2026 | Cricsheet; published once Cricsheet adds the playoffs |
| `wcpl-2026` | Women's Caribbean Premier League 2026 (4 teams, 3 games each; Top 3, first goes straight to the final) | Cricsheet; 2027 is rolled forward from it |
| `lpl-2026` | Lanka Premier League 2026 | Cricsheet |
| `bpl-2025-26` | Bangladesh Premier League 2025-26 | Cricsheet |
| `wbbl-2025-26` | Women's Big Bash League 2025-26 (Top 4; first goes straight to the final, third plays fourth in the Knockout) | Cricsheet, plus one abandoned match |
| `wbbl-2026-27` | Women's Big Bash League 2026-27 (29 Oct - 5 Dec 2026; labelled 2026) | CricketData in season (fixed series id), Cricsheet once complete |
| `super-smash-men-2025-26` | Super Smash 2025-26, men (4 points a win, 2 a tie or no result; Top 3, first goes straight to the final) | Cricsheet, filtered by gender, plus three abandoned matches |
| `super-smash-women-2025-26` | Super Smash 2025-26, women (bonus point for 150 runs or a fast chase, win or lose) | Cricsheet, filtered by gender, plus one abandoned match |
| `super-smash-men-2026-27` | Super Smash 2026-27, men (27 Dec 2026 - 30 Jan 2027, published by NZC on 12 Oct 2026; its final season, with both finals at Kennards Hire Community Oval, Auckland) | CricketData in season, Cricsheet once complete |
| `super-smash-women-2026-27` | Super Smash 2026-27, women (same dates and finals venue) | CricketData in season, Cricsheet once complete |
| `t20-blast-2026` | T20 Blast 2026, men: three groups of six; the top two in each and the two best thirds reach the quarter-finals (4 points a win) | Cricsheet, plus the targets of two shortened matches and Sussex's 2-point deduction; 2027 is rolled forward from it |

Build one league, or every configured league, then the site's `data/leagues.json` index is rewritten:

```bash
venv/bin/python extract_table.py --league wpl-2026
venv/bin/python extract_table.py --league all --source cricsheet
```

`--source auto` (the default) uses CricketData when a league configures it and Cricsheet otherwise. Each league page is at `/league/<id>/`; the site root is the landing page.

Seasons roll forward on their own: once a competition's newest configured season is over, the next one is created from it in memory (same teams and rules, dates a year later and marked tentative, no fixed CricketData series id), so `--league active` keeps building new seasons without new files. CricketData finds the new series by name and season label. When a season changes teams, format or dates, add a real config for it; the first build of a rolled season reports a team mismatch as a warning.

CricketData names a season inside one calendar year by that year ("SA20, 2025", "Womens Big Bash League 2026") and one that spans New Year by both ("Big Bash League 2025-26", "SA20, 2025-26"). Discovery needs the season label in the series name, so the WBBL and ILT20, played between October and December, are labelled by their year (a year label also matches a "2026-27" name). Once CricketData lists a series, its id can be fixed in `sources.cricketdata.seriesId`, as for WBBL 2026. Winners are read from CricketData's result text by team name or alias, ignoring punctuation, so aliases cover the names CricketData uses, such as the Super Smash's associations ("Northern Knights", "Central Districts"), and "Durbans Super Giants won" counts for Durban's Super Giants.

To add a league season:

1. Copy a similar config in `leagues/` and update teams, games per team, qualification tiers, and playoff stages.
2. Cricsheet has no file for matches abandoned before a ball was bowled; list them under `extraResults`.
3. Build it and compare the table with the official one, then add the official points and NRR to `OFFICIAL_TABLES` in `tests/test_cricsheet.py`.

Live odds work for any league whose config has a CricketData source; the others show completed seasons. Bonus points are simulated at the rate seen in the previous season (`bonusSimulationRate` for winners, `bonusLoserSimulationRate` for losers). A tie that stands, as in the Super Smash, is read from CricketData's match status.

## World Test Championship

The ICC World Test Championship 2025-27 (`leagues/wtc-2025-27.json`, `"engine": "wtc"`) is cricket with its own engine, `wtc.py`, its rating model, `wtc_model.py`, and its own page (`src/wtc/WtcPage.tsx`) at `/league/wtc-2025-27/`. It is listed under Cricket and found by "Test" or "WTC" in the league picker. Rules, the official table check and the backtest are recorded in [docs/audits/wtc-2025-27.md](docs/audits/wtc-2025-27.md).

**Rules** ([Playing Conditions 2025-2027](https://images.icc-cricket.com/image/upload/prd/xgmt8r5r41onkqbb5nxv.pdf), clauses 6.4, 12.9 and 16.9-16.13; [Competition Regulations](https://images.icc-cricket.com/image/upload/prd/doztximb3sxhwcc4oo3f.pdf) 8-10):

- Nine teams, six series each (three home, three away) of two to five Tests: 27 series and 71 Tests.
- A win is 12 points, a tie 6, a draw 4. An abandoned Test is a draw, unless the pitch or outfield is rated unfit, when the visitors get a win's points (still a draw in the records and for series wins). A match conceded, awarded or forfeited (unacceptable non-compliance) is a win for the other side. A Test not played for an accepted reason is left out of the percentage.
- One point off per over short of the over rate, kept in the config's `deductions` with the Test and the ICC's media release.
- Teams are ranked by percentage of points (PCT), compared exactly; ties go to series wins, away PCT, then the ICC Test ranking at the end of the window (`rankings` in the config holds the latest one until then). The Playing Conditions close the window on 30 April 2027; the Regulations say March, with the ranking taken on 1 April 2027. The page names both.
- The top two meet at The Oval on 9-13 June 2027 with a reserve day; a drawn, tied or abandoned final makes them joint champions.

**Data**, in order of precedence:

1. The config's `results`: Tests Cricsheet cannot describe (abandoned without a ball, an unfit pitch, awarded, forfeited) or has not added yet, each with its source. On 21 November 2026 it held four Tests Cricsheet had not added.
2. Cricsheet's men's Test archive (`tests_male_json.zip`), matched to the schedule by teams and a start within three days. A Cricsheet Test between two championship teams that matches nothing is reported, unless it is listed under `otherTests` (the MCG's 150th anniversary Test).
3. CricketData, with `CRICDATA_API_KEY`: each series with a Test under way or finished in the last three weeks without a Cricsheet result is read from its `series_info` (series found by "<visitor> tour of <host>" and the year, cached in `.cache/fixtures/cricketdata-wtc-series.json`, or fixed with `cricketdata.seriesId` on the series). A Test under way is shown and never counted. The final is read the same way while Cricsheet lacks it, or set by hand with `final.result`.

The schedule lives in the config, with the country each Test is played in, so a postponed, cancelled (`"status": "cancelled"`), moved or added Test, a series cut or lengthened, or a "home" series at a neutral ground (`"country": "UAE"`) is a config edit. A Test known only by its month (`"start": "2027-02"`) is tentative and never assumed to be under way. A finished Test with no result yet is simulated as still to play, with a warning. The next cycle is not rolled forward: 2027-29 needs its own config once its format is known.

**Model** (`wtc_model.py`): a Davidson model of each Test's result. A side's strength is its rating plus home advantage when the Test is in its own country (by the ground, not the series, so a neutral ground gives none), with a home advantage fitted for each country but shrunk, as the backtest preferred, almost entirely to the overall one. Draws are likelier between close sides; their rate depends on the country of the ground and on the era (a draw trend, fitted). Ratings are fitted on every men's Test in Cricsheet since 2001 by penalised maximum likelihood, older results losing weight. The remaining Tests are simulated 20,000 times with the ratings held (drift did not help in the backtest), teams level on PCT split by the tie-breakers, then the final at The Oval (England would be at home), where a draw means joint champions.

**Backtest** (`scripts/backtest_wtc.py`; `--tune` reruns the settings search):

- Before each of the 242 championship Tests of 2019-21, 2021-23, 2023-25 and 2025-27 so far (Tests between the nine teams in each window, less series arranged outside it: England and New Zealand's four Tests in 2019-21 and two in February 2023), the model was fitted on the Tests finished before it started and its win, draw and loss chances were scored against home-win, draw and away-win base rates (the shares of the previous four years' Tests):

  | Cycle | Tests | RPS (base rates) | Log loss (base rates) | Draws predicted / seen |
  | --- | ---: | --- | --- | --- |
  | 2019-21 | 60 | 0.1940 (0.2281) | 0.8695 (0.9567) | 13.9% / 13.3% |
  | 2021-23 | 69 | 0.1755 (0.2264) | 0.8505 (1.0037) | 14.7% / 17.4% |
  | 2023-25 | 69 | 0.2299 (0.2554) | 0.8783 (0.9292) | 12.3% / 5.8% |
  | 2025-27 so far | 44 | 0.2258 (0.2417) | 0.9356 (0.9599) | 9.6% / 11.4% |
  | All | 242 | 0.2048 (0.2379) | 0.8786 (0.9628) | 12.9% / 12.0% |

- The same script rebuilds the final tables of 2021-23 and 2023-25 from Cricsheet and the ICC's over-rate deductions; both match the ICC's to two decimals.
- Settings, by a two-pass coordinate search on that log loss; on the final 242 Tests, changing any one setting from the chosen ones scores worse: a half-life of 12 years (8 years 0.8795, 20 years 0.8788; in the search 2 years scored 0.9008 and 4 years 0.8863), rating ridge 2 (1: 0.8791, 4: 0.8808), home-advantage ridge 256 (64: 0.8786, the same; 4 and 16 were worse in the search) and draw ridge 2 (0.5: 0.8792, 8: 0.8789), with the draw trend (without it 0.8999 in the search). The long half-life works with the draw trend: strengths change slowly, while draws have become much rarer (17-37% of Tests a year in 2003-2013, 4-9% in 2024-2026).
- Season odds: at 25%, 50% and 75% of 2021-23 and 2023-25 (the cycles with today's 12-6-4 points; 2019-21 gave each series 120 points and switched to percentages mid-cycle), the rest of the cycle was simulated from the table at the time, deductions made by then included, and the chances of reaching the final scored a Brier score of 0.0627, against 0.2222 for the table at the time and 0.1728 for a no-skill guess. Rating drift: none 0.0627, 0.1 0.0627, 0.2 0.0632, 0.3 0.0634, 0.5 0.0653, so none is used. Predicted v observed by bin: 0-20% 0.042 v 0.000 (35 team-checkpoints), 20-40% 0.310 v 0.250 (4), 40-60% 0.500 v 0.400 (5), 60-80% 0.663 v 0.889 (9), 80-100% 0.818 v 1.000 (1); six checkpoints make small bins.

**Exact claims:** "Through", "Out", "In control", "Needs help" and "Level at best", each team's best and worst possible PCT, the fewest wins that keep a chance and the wins that would guarantee a final place come from a search over every remaining result, ties included, never from the simulation. When two teams could finish level on PCT for a final place, the page says so instead of guessing the tie-breakers. They take the deductions already made into account; deductions still to come could change them, which the page says.

**Page:** the PCT table (M, W, L, D, deductions, points, PCT to two decimals, final and title odds; on phones W, L and D move to the team panel), what each team needs, a team panel (`#team=IND`), the final (venue, dates, joint-champion rule, odds of reaching it, winning it outright and sharing it), the Tests that swing the race most, every series Test by Test, final-place chances and the method. Designed states: pre-cycle, in season, final ahead (the table settled, finalists' odds), final under way, champions and joint champions.

**Limitations:** no player availability, toss, pitch or weather; the reserve day is not modelled (the draw rate is a five-day Test's); future over-rate deductions are not simulated; the last tie-breaker uses the latest ranking in the config until the window's ranking date.

## Football

The Premier League, La Liga, Bundesliga, Serie A, Ligue 1, EFL Championship, Ligue 2, Eredivisie, Primeira Liga, Süper Lig, Women's Super League and Scottish Premiership use rolling configs (`leagues/epl.json` and so on, `"sport": "football"`). A rolling config describes the competition, not one season: the `season` rule (`startMonth`, `endMonth`, a `label` such as `{year}-{yy}` and a `feed` such as `epl-{year}`) works out the current season, so a new season is picked up on 1 August (1 July in Scotland, which starts in late July) without a new file. Payload ids carry the season, for example `epl-2026-27`.

- Fixtures and results: [FixtureDownload](https://fixturedownload.com/) JSON feeds, no key. Credit it on the site. The standings are computed from results and were checked against the official tables of every league.
- Tiebreakers: goal difference, then goals scored; `"tiebreak": "head-to-head"` (Portugal) ranks teams level on points by their games against each other first, and `"head-to-head-complete"` (Spain, Italy) does so once they have met home and away. A config can instead list its league's own steps in order (`football.TIEBREAK_STEPS`): `goal-difference`, `goals`, `wins`, `away-wins`, `head-to-head` (points, then goal difference in the games between the teams still level), `head-to-head-complete` (the same once they have all met home and away) and `head-to-head-goals-complete` (also goals in those games). `"goals-then-head-to-head"` (Scotland, [SPFL Rule C36](https://spfl.co.uk/admin/filemanager/images/shares/pdfs/June%202026%20Rules%20and%20Regs.pdf)) is shorthand for `["goal-difference", "goals", "head-to-head"]`: the games between the teams still level come last. A head-to-head step is applied once: teams it leaves level go on to the next step. Simulated seasons break ties by goal difference, then goals scored.
- Points deductions: with `sources.espn` set, each team is matched to ESPN's table by its record (played, wins, draws, losses, goals), with no name matching, and any points difference is applied as a deduction and listed in the notes. If ESPN is unavailable, nothing changes. When ESPN misses a sanction, list it under `deductions` with its `season` label, `team`, `points` and `source` (Crystal Palace's 3 WSL points in 2026-27); it applies only while ESPN's table shows no change for that team.
- Tiers per league in `tiers`: `top` tiers count table places from the top (title, top four), `bottom` ones from the bottom (relegation). `skip` leaves out places at the tier's edge, so Scotland's play-off tier (`bottom`, size 1, skip 1) is 11th place only; the table colours it as a middle zone. `shortLabel` is the column header on phones.
- Model (`football.py`): a time-weighted Poisson goals model (attack, defence, home advantage; 240-day half-life; promoted sides start below average) fitted on this and last season, then 20,000 simulated seasons. Each simulated season lets team strength drift, which backtesting on 18 league-seasons since 2022-23 showed is needed for calibrated early-season odds. Match predictions score 0.20-0.21 (ranked probability score) against 0.22-0.23 for base rates. A feed that starts with the current season (`season.firstYear`) has no previous one: the ratings use this season only and the notes say so.
- Leagues that split (`"split": {"after": 33, "size": 6}`, `football_split.py`): after 33 games the Scottish Premiership splits into a top six and a bottom six, each team plays the other five in its half once more, and no team can leave its half ([SPFL Rules C15-C17](https://spfl.co.uk/admin/filemanager/images/shares/pdfs/June%202026%20Rules%20and%20Regs.pdf)). Each pair's first three meetings are pre-split. The post-split fixtures are published only after round 33, so until they are in the feed every simulated season splits its own table and plays those games itself, the team that had fewer home games against an opponent hosting it (102 of the 120 real post-split home sides of 2021-22, 2022-23, 2024-25 and 2025-26; the SPFL swapped the rest to give every club two or three home games). Each half is ranked separately in every simulation; once the split has happened, the table keeps the halves apart (Hearts finished seventh in 2024-25 with more points than sixth), the Top 6 column becomes ticks, and real post-split fixtures replace the simulated ones as they appear. A dashed "Split" line marks the cut on the table.
- Scottish Premiership (`leagues/scottish-premiership.json`): title, Top 3, Top 6, the play-off place (11th, against the Championship play-off winner) and relegation (12th) ([SPFL Rules C18-C19, C24-C25](https://spfl.co.uk/admin/filemanager/images/shares/pdfs/June%202026%20Rules%20and%20Regs.pdf)). European places from 2026-27 follow [UEFA's 2026 association ranking](https://www.uefa.com/nationalassociations/uefarankings/country/#/yr/2026), where Scotland is 18th, and the current access list ([UEFA Champions League regulations 2026/27](https://documents.uefa.com/r/Regulations-of-the-UEFA-Champions-League-2026/27-Online)): the champions enter the Champions League second qualifying round, second and third the Conference League second qualifying round, and the Scottish Cup winners the Europa League, so fourth qualifies too when the cup winners finish in the top three. Check this note each summer; the allocation moves with the ranking. FixtureDownload has no Scottish season before 2026-27 (`season.firstYear`), so 2026-27 ratings use this season only, every club starting level with the first-season ridge of 4 (promoted St Johnstone get no promoted-side prior), and there is no FixtureDownload season to backtest. On ESPN's results for 2021-22, 2022-23, 2024-25 and 2025-26 (912 games), week-ahead predictions score 0.2039 (ranked probability score) fitted on the season so far and 0.1971 with last season too, against 0.2310 for base rates; title, top-three, top-six, play-off and relegation odds at six points of those seasons (rounds 7 to 33, through the split) score a Brier score of 0.055, against 0.092 for the table at the time and 0.133 for base rates. Ridge, half-life and drift were left as they are (no setting was better by more than 0.001; ridge 4, the first-season setting, scored best fitted on the season so far, 0.2030).
- The page shows the table with title, top-four and relegation chances, finishing-position chances per team, fixture predictions, the matches that swing a race most, recent results, and the biggest moves since the previous update.
- Süper Lig (`leagues/super-lig.json`, ESPN `tur.1` for deductions): 18 clubs, 34 rounds, and 16th to 18th go down ([TFF 2026-27 statute](https://www.tff.org/Resources/TFF/Documents/STATULER/2026-2027/2026-2027-sezonu-super-lig-musabakalari-statusu.pdf), Article 3). Teams level on points are ranked by the games between them, then overall goal difference and goals ([TFF Futbol Müsabaka Talimatı](https://www.tff.org/Resources/TFF/Documents/TALIMATLAR/Futbol-Musabaka-Talimati.pdf), Article 9: head-to-head points and goal difference, plus head-to-head goals when three or more are level). The [TFF table](https://www.tff.org/default.aspx?pageID=198) applies head-to-head only once the teams have met home and away: after six rounds of 2026-27 it ranks every tie by goal difference, and the [2025-26 final table](https://www.tff.org/default.aspx?pageID=1768) puts Kocaelispor above Alanyaspor and Gaziantep, and Kayserispor above Fatih Karagümrük, by head-to-head. Both are reproduced in `tests/test_super_lig.py`. Backtest (2023-24 to 2025-26, 1,024 matches): 0.197 against 0.226 for base rates; other half-lives (120, 365 days) and ridges (1, 4) were within 0.0007, so the shared settings stay.
- Ligue 2 (`leagues/ligue-2.json`, ESPN `fra.2` for deductions), from the [LFP's 2026-27 competition rules](https://www.lfp.fr/assets/26_27_Reglement_Competitions_08_09_2026_45d0881157.pdf):
  - Format: 18 clubs. The top two go up (Article 519). 3rd to 5th play the play-offs (5th at 4th, then the winner at 3rd), and the winner meets Ligue 1's 16th over two legs (Article 519 ter).
  - Relegation: the bottom two go down to Ligue 3, and 16th plays the Ligue 3 play-off winner over two legs (Article 519 bis). Tiers: Title, Promotion (top 2), Top 5, Relegation (bottom 2) and Bottom 3.
  - Tiebreakers (Article 518 ter): goal difference first, then head-to-head points and goal difference (only once both meetings are played), then goals, wins and away wins. Discipline comes after that, which the feed lacks.
  - Validation: the table matches the [LFP's](https://ligue1.com/fr/competitions/ligue2bkt/standings) after seven rounds (`tests/test_ligue_2.py`).
  - Ratings: FixtureDownload has no Ligue 2 season before 2026-27 (`season.firstYear`), so 2026-27 ratings start level for every club and use this season only.
- Women's Super League (`leagues/wsl.json`, ESPN `eng.w.1` for deductions):
  - Format: 14 clubs from 2026-27. 14th is relegated and 13th plays The Play-Off against the winner of BWSL2's 2nd v 3rd pre-qualifier ([WSL Football, 2026-27 fixtures](https://www.wslfootball.com/news/the-2026-27-fixtures-are-out)). The top three qualify for the Champions League ([official table key](https://www.wslfootball.com/standings/wsl)).
  - Tiers: Title, Champions League (top 3), Relegation (bottom 1) and Bottom 2.
  - Tiebreakers: goal difference, then goals scored, wins and head-to-head ([WSL Football](https://www.wslfootball.com/news/barclays-womens-super-league-explained)).
  - Validation: the table matches the official one (`tests/test_wsl.py`).
  - Backtest (2024-25 and 2025-26, 263 matches): 0.175 against 0.242 for base rates. Other half-lives and ridges were within 0.002, so the shared settings stay.

To add a football league, copy `leagues/epl.json`, set the FixtureDownload feed name, tiers and any team colours (teams without one get a generated colour), then run `venv/bin/python extract_table.py --league <id>`. A config's `notes` are added to the page's model notes, and `rules` (a summary and source links) documents the league's format. When FixtureDownload's feeds of a league start later than last season, set `season.firstYear` to the first one: that season's ratings then use its own results only, with every team starting level and a ridge of 4 instead of 2 (`FIRST_SEASON_RIDGE`: without a previous season, week-ahead predictions of 2023-24 to 2025-26 scored better that way in all eight leagues), and the page says so instead of warning about a missing previous season.

Backtest a league before publishing its odds: `scripts/backtest_football.py` predicts every past match a week ahead, as the site would have, and compares the ranked probability score with home/draw/away base rates; it also scores the title, top and bottom chances at 25%, 50% and 75% of each finished season against the final table (Brier score, next to a no-skill guess). `--half-lives` and `--ridges` try other model settings, and `--no-history` drops the previous season.

```bash
venv/bin/python scripts/backtest_football.py --league epl --seasons 2023 2024 2025
```

## European Cups

The UEFA Champions League, Europa League and Conference League (`leagues/champions-league.json`, `europa-league.json`, `conference-league.json`) are rolling football configs with `"engine": "european_cups"`, built by `european_cups.py`; they differ only in the UEFA competition id (`sources.uefa`: 1, 14 and 2019). The Conference League's league phase is six games per club instead of eight; the knockout format is the same. The season runs September to June, and the payload id carries the season, for example `champions-league-2026-27`.

- **Data** comes from the public JSON services behind uefa.com (`uefa.py`). No key is needed, but they are unofficial for third parties, like ESPN's, so every download is cached and a failed refresh falls back to the last good copy. Match data covers every qualifying and main-draw match, with 90-minute, extra-time and shoot-out scores and the winner of each tie. The official league-phase table is also used.
- **Table:** the 36-club league phase is ranked by UEFA's criteria: points, goal difference, goals, away goals, wins, away wins, then the opponents' combined points, goal difference and goals. UEFA's published order is used when it agrees with the results on every club's record. The 2025-26 tables of all three competitions are reproduced exactly (`tests/test_european_cups.py`).
- **Model:** a Poisson goals model (attack, defence, home advantage; a 730-day half-life) fitted on every UEFA club match from this season and the three before, qualifiers included.
  - Domestic league games from FixtureDownload are added at a quarter weight. They come from England, Spain, Germany, Italy, France, the Netherlands, Portugal, Scotland and Turkey, and are linked to UEFA clubs by name only when the match is unambiguous.
  - Each club is rated as its country's level plus its own difference from it, shrunk hard. A club with three European games and no domestic results then sits near its compatriots instead of being rated on three scores.
- **Backtest:** week-ahead predictions of the 1,062 main-draw matches of 2024-25 and 2025-26 in the three competitions score 0.2033 (ranked probability score). That compares with 0.2065 without country levels, 0.2082 also without domestic games, and 0.2323 for home/draw/away base rates. Season-long strength drift (0.1) was chosen by scoring top-8, top-24, round-reached and title odds at five checkpoints of those six competitions.
- **Simulation:** the rest of the league phase and the knockouts are simulated 20,000 times:
  - The knockout play-offs pair places 9/10 v 23/24, 11/12 v 21/22, 13/14 v 19/20 and 15/16 v 17/18.
  - The top eight meet the play-off winners of the matching pair.
  - Each top-eight pair is split between the two halves of the bracket.
  - Two-legged ties go to extra time and then penalties (a coin flip).
  - Real draws and results replace the simulated ones as they happen.
- **Page:** the table with Top 8, Top 24, Quarter-final and Title odds, fixture predictions, the matches that matter, and, from the knockout play-offs on, a bracket with aggregate scores.
- **Known limitation:** a club from a strong country with no domestic results in the data (a second-division cup winner, say) starts at its country's average until its European results move it.

## MLS And Football Playoffs

Major League Soccer (`leagues/mls.json`) is a rolling football config with `"engine": "football_playoffs"`, built by `football_playoffs.py`: football.py's table and goals model plus conference tables, seeding and a playoff bracket. The season runs February to December, and the payload id carries the year (`mls-2026`).

**Data**

- The regular season comes from FixtureDownload (`mls-{year}`).
- ESPN's public scoreboard (`usa.1`) supplies the playoff results and cross-checks every FixtureDownload score; where they differ, ESPN's score is used and the page lists the change. The 2026 feed had three wrong: LA Galaxy 1-3 St. Louis and LAFC 3-1 Real Salt Lake (22 July) were reversed, and Orlando City 1-2 Chicago (19 August) was 1-0. ESPN's scores agree with [mlssoccer.com](https://www.mlssoccer.com/standings/2026/conference).
- ESPN's table supplies the order of teams our tiebreakers cannot separate (it matches mlssoccer.com) and any points deductions. It is used only when every club's record agrees with the results.
- Both ESPN downloads are cached in compact form; if ESPN fails or changes its format, the last good copy is used with a warning, and with no copy at all the page leaves out title odds after the regular season.
- FixtureDownload names teams differently from season to season (2025's "New York" is 2026's "Red Bull New York") and from ESPN, so `aliases` maps every spelling to one name.

**Rules** ([2026 Competition Guidelines](https://www.mlssoccer.com/news/2026-mls-competition-guidelines), [2026 playoff schedule](https://www.mlssoccer.com/news/major-league-soccer-announces-audi-2026-mls-cup-playoffs-schedule))

- 30 clubs in two conferences of 15, 34 games each; 3 points a win, 1 a tie.
- Ties on points: total wins, goal difference, goals scored, head-to-head points then goal difference (same conference only; new in 2026, [2025 guidelines](https://www.mlssoccer.com/news/2025-mls-competition-guidelines)), fewest disciplinary points (not in any keyless data, so ESPN's order settles it), away goal difference, away goals, home goal difference, home goals.
- The top nine in each conference reach the Audi MLS Cup Playoffs:
  - Seeds 8 and 9 meet in a Wild Card match at the 8th seed. A level game goes straight to penalties.
  - Seeds 1-7 go straight to Round One, best of three: 1 v the Wild Card winner, 4 v 5, 2 v 7, 3 v 6. The higher seed hosts games 1 and 3, and every level game goes straight to penalties.
  - The Conference Semifinals (1/8/9 v 4/5, 2/7 v 3/6, no reseeding), Conference Finals and MLS Cup are single matches with extra time and penalties, hosted by the higher seed. MLS Cup is hosted by the finalist higher in the Supporters' Shield standings.
- The Supporters' Shield goes to the best regular-season record.

**Checks** (`tests/test_football_playoffs.py`, offline fixtures in `tests/fixtures/mls-2025.json` and `mls-2026.json`)

- The 2026 conference tables on 3 October 2026 (404 of 510 games) match [mlssoccer.com](https://www.mlssoccer.com/standings/2026/conference) for all 30 clubs: played, wins, losses, ties, goals, points and order. Level teams are split by wins before goal difference (New England above Miami, Red Bull New York above New York City and Cincinnati).
- The final 2025 tables match [mlssoccer.com](https://www.mlssoccer.com/standings/2025/conference).
- The 2025 playoffs are rebuilt from the final table and ESPN's games: every Wild Card, Round One series, semifinal, final and MLS Cup score, with Inter Miami as champion ([results](https://www.mlssoccer.com/playoffs/2025/news/who-s-left-audi-2025-mls-cup-playoffs-teams-matchups-results), [MLS Cup](https://www.mlssoccer.com/playoffs/2025/news/champions-inter-miami-lionel-messi-win-mls-cup-over-vancouver-whitecaps)).
- A mid-playoff state (4 November 2025) checks that series under way start from their real score and that title odds go only to teams still in.

**Model:** football.py's goals model and settings: a 240-day half-life, ridge 2, strength drift 0.2, and expansion sides starting below average. `scripts/backtest_football_playoffs.py --league mls` backtested them on 2024 and 2025:

- Week-ahead predictions of all 1,003 games score 0.2237 (ranked probability score) against 0.2315 for home/draw/away base rates (2024: 0.2267 v 0.2325; 2025: 0.2207 v 0.2306). The best half-life and ridge tried (120 days, ridge 4) scored 0.2229, too close to change. MLS is harder to predict than Europe's leagues (0.20-0.21).
- Season odds at 25%, 50% and 75% of both seasons scored a mean Brier of 0.0707-0.0709 for every drift from 0.1 to 0.25 (0.0712 at 0, 0.0711 at 0.3), so the European drift of 0.2 stays. Playoff-place odds by bin, predicted v observed (teams): 0.04 v 0.04 (27), 0.22 v 0.12 (17), 0.41 v 0.33 (21), 0.59 v 0.68 (28), 0.83 v 0.84 (25), 0.97 v 0.98 (59); the middle bins are small.
- With 2023 added (no 2022 feed, so early 2023 odds rest on that season alone), drift 0.3 scored best, which is why the drift is kept in the config (`model.drift`).

**Page:** one table per conference with the Wild Card and playoff lines, an overall table (the Supporters' Shield race), Playoffs, Top 7 (straight to Round One), Supporters' Shield and MLS Cup odds, conference-position chances, and, once the regular season ends, the bracket with series scores and match scores (penalties noted).

**NWSL** (`leagues/nwsl.json`) uses the same engine with one table. The season runs March to November, and the payload id carries the year (`nwsl-2026`).

- **Data:** FixtureDownload (`nwsl-{year}`) and ESPN (`usa.nwsl`), as for MLS. FixtureDownload's NWSL feeds also list the playoffs (2025: 182 regular-season games and 7 playoff games). The engine cuts a feed to its regular season and takes the playoffs from ESPN, which has shoot-out scores: FixtureDownload lists Washington's 2024 semifinal win on penalties over Gotham as a draw. ESPN also corrects two 2025 FixtureDownload scores, swapped between two games on 14 June (Chicago 2-2 Seattle, Kansas City 4-2 Louisville), and supplies one that is missing (Seattle 1-0 Louisville, 16 September). The 2026 feed agrees with ESPN.
- **Rules** ([2026 Competition Rules & Regulations](https://images.nwslsoccer.com/image/private/t_q-good/prd/hxoaampu8dszzp4ysbss.pdf), June 24 update, from [Rules & Policies](https://www.nwslsoccer.com/rules-and-policies)):
  - 16 clubs in one table, 30 games each (15 home, 15 away); 3 points a win, 1 a draw.
  - Ties on points: goal difference, most wins, most goals, head-to-head points, head-to-head goals, fewest disciplinary points (not in any keyless data, so ESPN's order settles it), then a coin flip or drawing of lots. Each step separates the teams it can and those still level go on to the next; the head-to-head steps count the games between the teams still level.
  - The top eight reach the single-elimination playoffs. Quarterfinals are 1 v 8, 2 v 7, 3 v 6 and 4 v 5, and the semifinals 1/8 v 4/5 and 2/7 v 3/6 (no reseeding), both hosted by the higher seed unless its venue is unavailable. A level game has two 15-minute periods of extra time, then penalties. The [2025 playoffs page](https://www.nwslsoccer.com/playoffs) gives the same format and tiebreakers.
  - The NWSL Championship is at a predetermined venue. The 2026 final is at [Audi Field](https://www.nwslsoccer.com/news/2026-nwsl-championship-presented-by-google-pixel-to-be-staged-at-audi-field-in-washington-d-c) on 21 November, the Washington Spirit's home, so the Spirit would play it at home and any other finalist on neutral ground. 2024's was at Kansas City's [CPKC Stadium](https://www.nwslsoccer.com/news/nwsl-announces-2024-championship-to-be-held-at-cpkc-stadium-in-kansas-city) and 2025's at Bay FC's [PayPal Park](https://www.nwslsoccer.com/news/2025-nwsl-championship-presented-by-google-pixel-to-be-staged-at-paypal-park-in-san-jose-california). Add each season's ground to `homeGround`. The [2026 competition calendar](https://images.nwslsoccer.com/image/private/t_q-good/prd/t44dgf8cncchutomw9no.pdf) has the quarterfinals on 6-8 November and the semifinals on 14-15 November.
  - The NWSL Shield goes to the club that tops the table.
- **Checks** (`tests/test_nwsl.py`, offline fixtures in `tests/fixtures/nwsl-2025.json` and `nwsl-2026.json`):
  - The 2026 table on 4 October 2026 (213 of 240 games) matches [nwslsoccer.com](https://www.nwslsoccer.com/standings/index) for all 16 clubs: played, wins, losses, draws, goals, points and order. It does so with ESPN's table and without it. Goal difference comes before wins, which puts Angel City above North Carolina.
  - The final 2025 table matches nwslsoccer.com's, without the feed's playoff games.
  - The 2025 playoffs are rebuilt from the final table and ESPN's games, every score included. Gotham, the 8th seed, beat Kansas City after extra time, then Orlando, then Washington in the final; Washington's quarterfinal went to penalties (nwslsoccer.com's [playoffs](https://www.nwslsoccer.com/playoffs) and [final](https://www.nwslsoccer.com/news/mvp-rose-lavelle-leads-gotham-to-second-nwsl-championship-victory-over-washington-spirit)). Checked by hand, not in the tests: the 2024 table also matches nwslsoccer.com's, Angel City's 3-point deduction included, and the 2024 bracket ends with [Orlando's title](https://www.nwslsoccer.com/news/orlando-pride-lifts-first-nwsl-championship-trophy-2024-nwsl-championship-recap).
  - A mid-playoff state (10 November 2025) checks the fixed semifinals and that title odds go only to the four teams left. A toy final checks that only the ground's own club gets home advantage.
- **Model:** football.py's settings. `scripts/backtest_football_playoffs.py --league nwsl` backtested them on 2024 and 2025. FixtureDownload has no NWSL feed before 2024, so 2024 is rated on its own games.
  - Week-ahead predictions of 364 games score 0.2201 (ranked probability score) against 0.2368 for home/draw/away base rates (2024: 0.2230 v 0.2411; 2025: 0.2172 v 0.2324).
  - Ridge 4 scored 0.2184-0.2187 at every half-life, but most of that gain is in 2024, which has no previous season. In 2025 the gain is 0.0010 (0.2162 v 0.2172). Half-life moved the score by 0.0003 at most, so the shared settings stay.
  - Season odds at 25%, 50% and 75% of both seasons (Playoffs, Top 4, NWSL Shield and Championship) scored a mean Brier of 0.0643 at drift 0.1, 0.0631 at 0.2, 0.0623 at 0.3 and 0.0626 at 0.4, against 0.145 for the share of clubs that make each. The 0.0008 between 0.2 and 0.3 rests on six checkpoints, so 0.2 stays.
- **Page:** the table with lines after 4th (home quarterfinal) and 8th (playoffs), Playoffs, Top 4, NWSL Shield and Championship odds, position chances, and, from the quarterfinals, the bracket with match scores (extra time and penalties noted).

**The engine** (`football_playoffs.py`) is for any football league that ends in playoffs:

- `conferences` (each team has a `conference`), or none for one table.
- `tiebreakers`, in order: `wins`, `goal-difference`, `goals-for`, `head-to-head` (points, then goal difference), `head-to-head-points`, `head-to-head-goals`, `away-goal-difference`, `away-goals`, `away-goals-per-game`, `home-goal-difference`, `home-goals`, `home-goals-per-game`.
- `playoffs.rounds`, played in each conference, or once across them with `"across": true`:
  - `match`: `single`, `series` (`bestOf`, `hosts` such as `1-1-1`) or `two-legged` (aggregate goals; the lower seed hosts the first leg, unless a real first leg was at the higher seed's ground, and extra time and penalties are played at the second leg).
  - `decider` for a level match or tie: `extra-time` (then penalties), `penalties` or `higher-seed`.
  - `pairs` fix the bracket, from seeds (`8`), winners (`"WC.1"`), losers (`"Q.1.loser"`) and, across conferences, `"East:CF.1"`. `teams` with no pairs reseeds the round, best seed left against the worst. Teams that enter later have a bye.
  - The better seed hosts unless the round is `neutral`; across conferences, the better overall record does. A neutral round of single matches can name, per season, the club whose ground it is at (`"homeGround": {"2026": "Washington Spirit"}`): that club plays it at home, in the simulation and in the fixture's odds.
- Tiers: `playoffs`, `seed` (top N of a conference), `top`/`bottom` (league table places), `best-record`, `champion` and `round` (reaching a round).
- A feed that also lists the playoffs (the NWSL's and the A-Leagues') is cut to its regular season: the clubs that miss the playoffs play no more games, so a club's games beyond theirs are playoff games, as are games of placeholder sides ("To be announced"). ESPN's copies of the playoff games fill the bracket.
- A season that crosses New Year (`season.endMonth` before `startMonth`) is read from ESPN's scoreboards for both calendar years, keeping the games ESPN files under that season. A league in one table shows place and points for each club instead of an MLS-style record and seed.
- Penalties are a coin flip and extra time is a third of a match. Real results from ESPN replace simulated ones (series start from their real score, a played first leg counts), and a real game that does not fit the bracket leaves title odds out with a warning.

## A-League Men

The A-League Men (`leagues/a-league-men.json`) is a rolling football config with `"engine": "football_playoffs"`, seeded as one table. The season runs October to June (the 2026-27 Grand Final is on 3-6 June 2027), and the payload id carries it (`a-league-men-2026-27`). The page opens each October with pre-season odds.

**Data**

- FixtureDownload's `aleague-men-{year}` feed has the regular season and, once they are known, the finals, which are cut off as for the NWSL. For 2023-24, 2024-25 and 2025-26 the split gives 162, 169 and 156 regular-season games, as ESPN has, and the seven finals of each season; every FixtureDownload score of those seasons, finals included, agrees with ESPN's.
- ESPN (`aus.1`) supplies the finals results, with shoot-outs, cross-checks every score, and supplies the official order and any deductions. Its scoreboard is by calendar year, so each season is read from two years. Feed names that differ from ESPN's ("Auckland" and "Auckland FC") are mapped in `aliases`.

**Rules** ([Isuzu UTE A-League Men 25/26 Competition Rules Summary](https://aleagues.com.au/more/official-documents/); [2026-27 fixture](https://aleagues.com.au/news/aleague-men-2026-2027-fixture-list-revealed-key-dates-fixture-information/))

- 12 clubs, Auckland FC and Wellington Phoenix from New Zealand among them (no special handling), 26 games each: home and away against everyone plus four third meetings, over 28 matchweeks. 3 points a win, 1 a draw.
- Ties on points: goal difference, goals scored, wins, head-to-head points, head-to-head goal difference, fewest Fair Play points (not in any keyless data, so ESPN's order settles it), away goal difference, away goals per away game, home goal difference, home goals per home game, then a coin toss or lots. The best record wins the Premiers Plate.
- Finals Series, top six:
  - Elimination Finals: 3rd hosts 6th and 4th hosts 5th.
  - Semi-Finals over two legs on aggregate, with no away goals: 1st plays the lower-ranked Elimination Final winner and 2nd the higher-ranked one. 1st and 2nd may choose which leg to host; in 2023-24 to 2025-26 they always took the second, which the simulation assumes until a real first leg says otherwise.
  - The Grand Final is hosted by the higher-placed finalist.
  - A level match, or a tie level on aggregate after the second leg, goes to extra time and then penalties.
- The A-Leagues had not published 2026-27 competition rules by 3 October 2026, so these are 2025-26's; the 2026-27 fixture keeps 12 clubs and 26 games each.

**Checks** (`tests/test_a_leagues.py`, offline fixtures in `tests/fixtures/a-league-men-2025.json` and `a-league-men-2026.json`)

- The final 2025-26 ladder matches [aleagues.com.au](https://aleagues.com.au/ladders/a-league-men/2025-2026/) for all 12 clubs: played, won, drawn, lost, goals, points and order. The 2024-25 ladder (13 clubs, with Western United) also matches [aleagues.com.au](https://aleagues.com.au/ladders/a-league-men/2024-2025/) when built the same way.
- The [2026 Finals Series](https://aleagues.com.au/isuzu-ute-a-league-men-finals-series-2026/) is rebuilt from the final ladder and ESPN's games: Auckland (3rd) beat Melbourne City 7-6 on penalties and Sydney (5th) won at Melbourne Victory; Sydney beat premiers Newcastle on penalties after 2-2 on aggregate and Auckland beat Adelaide 4-1; Auckland won the Grand Final 1-0 at home. The same build reproduces the 2025 (Melbourne City) and 2024 (Central Coast Mariners) finals.
- A mid-finals state (10 May 2026) checks that semi-finals start from their first leg and that title odds go only to the four semi-finalists, and the 2026-27 pre-season build checks that the odds add up to the places on offer.

**Model:** football.py's goals model and settings (240-day half-life, ridge 2, new clubs start below average), with a strength drift of 0.3 (`model.drift`). `scripts/backtest_football_playoffs.py --league a-league-men --seasons 2024 2025`:

- Week-ahead predictions of 325 games score 0.2321 (ranked probability score) against 0.2353 for home/draw/away base rates: 0.2232 v 0.2362 in 2024-25, but 0.2417 v 0.2343 in 2025-26, when last season's ratings misled. The best half-life and ridge tried (120 days, ridge 4) scored 0.2309, too close to change.
- Finals, top-two, premiership and title odds at 25%, 50% and 75% of both seasons scored a mean Brier of 0.0895 with no drift, 0.0865 at Europe's 0.2, 0.0848 at 0.3 and 0.0839 at 0.4. At 0.2, finals chances of 10-30% (0.21 on average) came true for 38% of those clubs, against 20% (0.20 predicted) at 0.3; the bins are small (13 and 15 club-checkpoints). With 2023-24 added (no earlier feed), the larger the drift the better, up to 0.6, the largest tried. The A-League uses 0.3: most of the gain, without leaning hard on two seasons.

**Page:** the ladder with the Elimination Final and finals lines, Finals, Top 2 (a semi-final bye), Premiership and Championship odds, ladder-position chances, and, once the regular season ends, the bracket with match scores, semi-final aggregates and penalties.

## A-League Women

The A-League Women (`leagues/a-league-women.json`, ESPN `aus.w.1`) has the men's engine, finals format, tiebreakers and data handling (above). The payload id carries the season (`a-league-women-2026-27`), which starts on 17 October 2026.

- **Rules** ([Ninja A-League Women 25/26 Competition Rules Summary](https://aleagues.com.au/more/official-documents/); [2026-27 fixture](https://aleagues.com.au/news/aleague-women-2026-2027-fixture-list-revealed-key-dates-fixture-information/)):
  - 11 clubs, Wellington Phoenix from New Zealand among them, 20 games each over 22 matchweeks: home and away, with two byes per club.
  - Points, tiebreakers, the Premiers Plate and the top-six Finals Series are as for the men.
  - The 2026-27 rules were not published by 3 October 2026, so these are 2025-26's.
  - The 2023-24 rules ranked wins before goal difference. That put Western United third ahead of Melbourne Victory: ESPN's order and that season's Elimination Finals agree, and the build uses ESPN's order.
- **Data:**
  - FixtureDownload has no score for Newcastle Jets 1-5 Wellington Phoenix (1 February 2026); ESPN's fills it in.
  - ESPN pads some names ("Sydney FC ", "Western Sydney "); they are trimmed, then mapped in `aliases`.
  - For 2023-24 to 2025-26, setting the finals apart leaves 132, 138 and 110 regular-season games, ESPN's counts. Every other FixtureDownload score agrees with ESPN's, finals included.
- **Checks** (`tests/test_a_leagues.py`, fixtures `tests/fixtures/a-league-women-2025.json` and `a-league-women-2026.json`):
  - The final 2025-26 ladder matches [aleagues.com.au](https://aleagues.com.au/ladders/a-league-women/2025-2026/) for all 11 clubs: played, won, drawn, lost, goals, points and order. Sydney finish above Western Sydney on goal difference with one win fewer.
  - The [2026 Finals Series](https://aleagues.com.au/ninja-a-league-finals-series-2026/) is rebuilt from the final ladder and ESPN's games:
    - Elimination Finals: Victory (6th) won 3-1 at Canberra, and Brisbane beat Adelaide 3-0.
    - Semi-Finals: premiers Melbourne City beat Victory 2-0 on aggregate. 1st plays the lowest-ranked winner, so the semi-finals are reseeded, not 1st against the 4 v 5 winner. Wellington beat Brisbane 3-2 after extra time.
    - Grand Final: City won 3-1 at home.
  - Built the same way, the 2024-25 ladder (12 clubs) matches [aleagues.com.au](https://aleagues.com.au/ladders/a-league-women/2024-2025/). The 2025 finals (Central Coast Mariners, on penalties) and 2024 finals (Sydney) are reproduced too.
- **Model:** football.py's settings, including the strength drift of 0.2. `scripts/backtest_football_playoffs.py --league a-league-women --seasons 2024 2025`:
  - Week-ahead predictions of 248 games score 0.2282 (ranked probability score) against 0.2363 for base rates (2024-25: 0.2227 v 0.2335; 2025-26: 0.2351 v 0.2399).
  - The best half-life and ridge tried (180 days, ridge 4) scored 0.2272, too close to change.
  - Season odds scored a mean Brier of 0.0738 with no drift, 0.0735 at 0.2, 0.0742 at 0.3 and 0.0753 at 0.4, so 0.2 stays.
  - With 2023-24 added, 0.2 was best again (0.0777). That season's title odds were not scored: the backtest ranks it by the 2025-26 tiebreakers, so ESPN's finals do not fit its bracket.

## NFL, NBA, WNBA, NHL, MLB, NBL And WNBL

`leagues/nfl.json`, `nba.json`, `wnba.json`, `nhl.json`, `mlb.json`, `nbl.json` and `wnbl.json` are rolling configs too, with conferences, divisions, team colours and the playoff format. `us_sports.py` builds them:

- Data, no keys: FixtureDownload for the NFL, NBA, WNBA, NBL, WNBL and MLB; the NHL stats API (`api.nhle.com`) for the NHL, because it records overtime and shootout results (overtime losses are worth a point). Playoff rounds, "to be announced" placeholders and the NBA Cup, WNBA Commissioner's Cup and NBL Ignite Cup finals are left out of the regular season; games not yet on the NBA schedule are simulated against an average opponent; games never played when a schedule ends (MLB rainouts) are dropped.
- Tables: wins, losses, ties (NFL), overtime losses and points (NHL), win percentage, games behind, differential, last ten and streak, with league, conference and division views. Conference views are in seed order with the playoff line (and the NBA play-in line); a league seeded as one table (the WNBA, NBL and WNBL) shows its lines on the league table. The NBL and WNBL tables add points percentage, their tiebreaker.
- Seeding: NFL division winners take seeds 1-4 and three wild cards follow; the NBA seeds 1-6 directly and simulates the play-in for 7 and 8; the NHL takes three teams per division plus two wild cards; MLB division winners take seeds 1-3, the top two get byes, and three wild cards follow; the WNBA seeds its top eight 1-8 across the league, regardless of conference; the NBL's top six make the Finals, 1st and 2nd straight into the semi-finals and 3rd to 6th into a play-in; the WNBL's top five do, with 4th hosting 5th in an eliminator. Tiebreakers are simplified (win percentage, then division or conference record; points, games played and regulation wins in the NHL), except where a config lists the league's own (`playoffs.tiebreakers`): the WNBA table uses head-to-head record, record against teams at .500 or better, head-to-head points difference, then points difference; the NBL ladder uses points percentage (points scored over points conceded), which is how the NBL25 play-in put South East Melbourne above Sydney although Sydney won all three meetings. The WNBL has used the same rule since WNBL26 ([Basketball Australia](https://www.basketball.com.au/news/wnbl26-finals-race-fourth-place-permutations)); WNBL25 broke ties on head-to-head. Simulated seasons still break ties at random.
- Model: ratings from capped score margins with home advantage and a time decay, fitted on this and last season. The regular season is simulated 20,000 times with season-long strength drift, then the playoff bracket (single games in the NFL, best-of-3/5/7 series elsewhere) for title odds. Settings were chosen by backtesting the 2023-24 to 2025-26 seasons: week-ahead game predictions for the half-life, ridge and spread, and playoff odds at 25%, 50% and 75% of each season for the drift. Leagues with settings of their own (`LEAGUE_MODELS`) were backtested the same way with `scripts/backtest_us_sports.py`:

  | League | Seasons | Week-ahead games | Log loss (base rate) | Cap, half-life, last season, ridge, sigma | Drift (playoff-odds Brier) |
  | --- | --- | --- | --- | --- | --- |
  | WNBA | 2022-2026 | 1,312 | 0.609 (0.690) | 25, 120 days, 0.5x, 2, 11.5 | 4 (0.083) |
  | NBL | 2021-22 to 2025-26 | 729 | 0.647 (0.691) | 40, 60 days, 1x, 3, 15.75 | 7 (0.129) |
  | WNBL | 2021-22 to 2025-26 | 410 | 0.608 (0.692) | 35, 90 days, 1x, 0.5, 18 | 10 (0.119) |

- Tiers: playoffs, division title, a top seed (NFL, NBA and WNBA No. 1 seed, NBA top 6, WNBA top 4, NBL top 2, WNBL top 3, NBL and WNBL minor premiership, MLB bye, NHL Presidents' Trophy) and the title.
- Playoffs: once a regular season ends, results come from the MLB Stats API, the NHL stats API, ESPN's public scoreboard (NBA, WNBA and NBL; the NBA's own feed blocks automated requests) or the NFL feed's playoff rounds. Settled places show as ticks, finished series fix their winners, series under way start from their real score, and the rest of the bracket is simulated for title odds. Real tiebreakers only reorder teams level on record, so the seeding is matched to the real bracket by trying the orders of tied teams; if none matches, the title column is left out with a warning. This reproduces the 2025-26 playoffs of the NFL, NBA, NHL and MLB exactly, the WNBA's 2025 playoffs and 2026 first round, and the NBL's NBL25 and NBL26 finals (`tests/test_basketball.py`). ESPN's NBL games carry no round names, so each game is placed in the bracket by walking it in date order: it joins the unfinished series between its two teams. The Ignite Cup final, which ESPN lists as a postseason game, fits no series and is dropped; Ignite Cup finals at a neutral venue are skipped outright.
- WNBA format (from [wnba.com](https://www.wnba.com/news/2026-wnba-postseason-faq)): eight teams, best-of-three First Round (1-1-1), best-of-five Semifinals (2-2-1) and best-of-seven Finals (2-2-1-1-1) since 2025; 1 v 8 and 4 v 5 meet in one semifinal, with no reseeding. The series formats are in the config (`playoffs.series`), so a change of format is a config edit.
- NBL format (from [nbl.com.au](https://league.nbl.com.au/news/the-nbl26-finals-format-explained), used since NBL23): 3rd hosts 4th, and the winner meets 2nd; 5th hosts 6th, and the 3 v 4 loser hosts that winner for the semi-final against 1st. Semi-finals are best of three and the Championship Series best of five, with the higher ladder place hosting games 1, 3 and 5. NBL27 (2026-27, 33 games each) has not announced a different format.
- WNBL format (WNBL27, [wnbl.com.au](https://www.wnbl.com.au/news/wnbl-unveils-exciting-new-finals-format)): nine clubs and 22 games each with the Tasmania Jewels' arrival, and five finalists. 4th hosts 5th in a one-off eliminator whose winner meets 1st; 2nd meets 3rd. Semi-finals and the Championship Series are best of three, the higher place hosting games 1 and 3, as in [WNBL26](https://www.wnbl.com.au/news/wnbl26-finals-series-confirmed). No keyless source publishes WNBL finals results (ESPN has no WNBL, and the WNBL site's data service needs a key), so once the regular season ends the page shows the final ladder without title odds. Ignite Cup games count on the ladder; [the Ignite Cup Finals do not](https://www.nbl.com.au/news/the-hungry-jacks-nbl27-ignite-cup-schedule-tickets-rules-more).

## Formula 1

Formula 1 (`leagues/f1.json`, `"sport": "motorsport"`, `"engine": "formula1"`) is a rolling config built by `formula1.py`. The season runs March to December (`season.feed` is the year), and the payload id carries it (`f1-2026`). It has its own page (`src/f1/F1Page.tsx`), listed under Motorsport.

**Data:** the [Jolpica F1 API](https://github.com/jolpica/jolpica-f1) (`https://api.jolpi.ca/ergast/f1/`, the Ergast successor), no key: each season's calendar (`races`), race and sprint results (`results`, `sprint`) and published standings (`driverstandings`, `constructorstandings`). Requests are spaced 0.35 s apart (the limit is 4 a second) and capped at 450 an hour (the limit is 500). Every download is cached under `.cache/fixtures/jolpica/` (this season for three hours, last season for 30 days), and a failed refresh uses the cached copy; with no copy the league fails with a warning and the other leagues still build. Pages that split a race's results are joined up. A scheduled event more than three days past with no results is left out of the simulation as cancelled, with a warning.

**Rules** ([FIA 2026 Formula 1 Regulations, Section A](https://api.fia.com/system/files/documents/fia_2026_f1_regulations_-_section_a_general_provisions_-_iss_03_-_2026-06-25.pdf), Articles A2.1.4 and A2.2):

- 11 teams and 22 cars in 2026: Cadillac is new and Audi replaces (Kick) Sauber ([formula1.com line-ups](https://www.formula1.com/en/latest/article/2026-line-ups-confirmed-in-full-who-is-on-the-grid-for-next-season.3TyLfOUjOwpBKOp3KX1PiS)).
- Grand Prix points 25-18-15-12-10-8-6-4-2-1, sprint points 8-7-6-5-4-3-2-1 ([formula1.com sprint guide](https://www.formula1.com/en/latest/article/the-beginners-guide-to-the-f1-sprint.55yJBEiF7vYkZEwSV9lZJ9)). The fastest-lap point (2019-2024, top ten only) was [scrapped for 2025](https://www.formula1.com/en/latest/article/fastest-lap-point-to-be-scrapped-in-2025-after-latest-fia-world-motor-sport.4pUjDzWnGRN7KVWENLc1BY); the config keeps it for 2019-2024 seasons (`points.fastestLap.seasons`).
- A race stopped early scores on a reduced scale (Article A2.2.1) that results do not describe, so an event whose published points differ from the full scale is scored as published and listed in the notes. No 2022-2026 event needed this: every published result matches the rules.
- Drivers or teams level on points are ranked by race places: most wins, then most second places, and so on (Article A2.1.4 c); sprint places do not count. Qualifying, the last resort, is not modelled.
- Disqualified cars score nothing (older Jolpica seasons list them with a number and the status only).

**Checks** (`tests/test_formula1.py`, offline fixtures `tests/fixtures/f1-2025.json` and `f1-2026.json`, compact copies of the Jolpica downloads of 4 October 2026):

- The tables are computed from the race and sprint results. After round 16 of 2026 they match [formula1.com's drivers'](https://www.formula1.com/en/results/2026/drivers) and [constructors'](https://www.formula1.com/en/results/2026/team) standings and Jolpica's ([drivers](https://api.jolpi.ca/ergast/f1/2026/driverstandings/), [constructors](https://api.jolpi.ca/ergast/f1/2026/constructorstandings/)) for all 23 drivers and 11 teams: points, wins and order. Countback puts Norris (two wins) above Verstappen (one) on 188 points, Hülkenberg, Ocon, Alonso and Sainz in that order on 7, and Stroll, Bottas and Pérez on 0.
- The final 2025 tables match [formula1.com](https://www.formula1.com/en/results/2025/drivers) ([teams](https://www.formula1.com/en/results/2025/team)) and Jolpica for all 21 drivers and 10 teams, Norris champion on 423; countback splits Hülkenberg and Hadjar (51), Lawson and Ocon (38), Stroll and Tsunoda (33), and Colapinto and Doohan (0). Checked by hand, not in the tests: the final 2022, 2023 and 2024 tables also match Jolpica's, the fastest-lap point included.
- Each build compares its tables with Jolpica's published standings for the same round. When every points and wins total agrees but drivers level on points are in another order (qualifying, the last tiebreak), the published order is used; any other difference is a warning on the page.

**Model** (`formula1.ModelSettings`):

- Pace: a rank-ordered logit (Plackett-Luce) over each event's finishing order. A driver's strength is their skill plus their car's, rated per team and season, fitted with Newton's method on this season's and last season's races and sprints, results losing half their weight every 120 days. A car that does not see the flag is left out of that event's order (a crash late in a race says little about pace) and counts as a retirement.
- New rules: each season's car is pulled toward last season's car times a carryover, 0.4 normally and 0.15 in a season of new rules (2022, 2026; `regulationChanges`), so 2026's cars are rated almost entirely on 2026's races, and the page says so. Driver skill carries over in full, less the time decay. Teams that changed name carry their car over (`predecessors`: Audi from Sauber from Alfa Romeo, Racing Bulls from AlphaTauri).
- Retirements: each driver's chance blends their own retirement rate (time-weighted, race starts) with their team's and the field's, three starts of weight each; sprints use the field's lower sprint rate (on 4 October 2026, time-weighted: 5% of sprint starts against 18% of race starts).
- Simulation: the remaining races and sprints are played 20,000 times. Before each event every car's rating takes a random-walk step (shared by team-mates) and every driver's a smaller one, so over a whole season cars drift by 1.5 and drivers by 0.25; then retirements are drawn and the rest finish in Plackett-Luce order (strength plus Gumbel noise). Simulated ties use exact race-place countback across the whole field: wins, seconds, thirds and every lower place. Only otherwise identical records are split randomly; qualifying tiebreaks are not modelled. Drivers no longer in a seat keep their points. The line-up is the latest event's; before a season's first race it is last season's, with a warning.
- Outputs: every final championship position for each driver and constructor, including drivers no longer in a seat; title and top-three summaries remain available for compatibility. `analysis.positions` and `analysis.constructorPositions` map entrant IDs to percentage arrays, index 0 meaning exactly P1. Each entrant and each position totals 100% before rounding. Completed seasons use the checked official finishing order. Expected points and remaining-event win/podium favourites remain available. The expanded position matrix is not independently backtested; the historical calibration figures below describe the earlier title/top-three outputs.

[Full-position implementation and verification](docs/audits/f1-all-positions.md).

**Backtest** (`scripts/backtest_formula1.py`, 2022-2025; `--tune` reruns the search):

- Race winners: before each of the 92 Grands Prix the model was fitted on the results so far and gave each starter a chance of winning. Log loss 1.494 against 1.890 for chances in proportion to championship points (plus one; last season's before a first race) and 2.988 for equal chances; Brier score 0.647 against 0.790 and 0.950. By season: 2022 1.391 (points 2.028), 2023 0.791 (1.562), 2024 1.940 (2.038), 2025 1.787 (1.914).
- Settings, by coordinate search on that log loss (two passes; the figures below vary one setting from the final ones): half-life 120 days (45 days 1.521, 365 days 1.508), skill ridge 0.05 (1: 1.568, 4: 1.681), car ridge 1 (0.1: 1.536, 4: 1.509), sprint weight 0.1, so a sprint counts a tenth of a race (1: 1.508). Carryover hardly mattered: 0 to 1.0 within 0.0011 on 2023-2025 (0.4 best), and 0 to 0.9 within 0.007 on 2022, the one new-rules season (0.15 best, 1.391; 0.9 1.398). The retirement prior of 3 starts scores 0.0017 worse than 0.5 and is kept so that a driver with no retirements yet still has a fair chance of one.
- Season odds: at 25%, 50% and 75% of each season (12 checkpoints) the drivers' title, top-three and constructors' title odds scored a mean Brier score of 0.0195, against 0.0256 for the table at the time and 0.0848 for base rates (title 0.0078 v 0.0237, constructors 0.0308 v 0.0333). Top-three odds alone did slightly worse than the table at the time (0.0258 v 0.0237). Drift was chosen on this: no drift 0.0205, cars 1.5 and drivers 0.25 0.0194, cars 3 0.0207. Predicted v observed by bin: 0-2% 0.000 v 0.002 (516), 2-10% 0.051 v 0.045 (22), 10-30% 0.161 v 0.111 (18), 30-70% 0.512 v 0.565 (23), 70-90% 0.831 v 0.800 (15), 90-100% 0.985 v 0.969 (32). Four seasons and four champions make small bins.

**Page:** drivers' and constructors' full-field position matrices (P1 through the number of championship entrants), with a default All positions view and a Standings toggle retaining points, wins, podiums and title summaries. Wide tables scroll within their own labelled keyboard-focusable regions; participant names stay visible. Missing or malformed distributions are marked unavailable rather than filled with zeros. Completed seasons show actual final standings. The page also includes the next four races and sprints with the favourites' win and podium chances, recent results with each podium, and how the odds work. The home page facts read like "Drivers' title favourite: ANT 99.7%" and "Constructors' title favourite: MER 99.4%".

**Limitations:** no track, qualifying, grid-penalty or weather effects; a simulated retirement scores nothing, though a late retirement can be classified and score; a shortened race is simulated at full points; ties the race places cannot split are settled by lots, not qualifying; and the new-rules carryover rests on one season (2022).

## Setup

```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt

cd frontend/ipl-analyzer-frontend
npm ci
```

## Daily Data And Social Workflow

The data workflow (`.github/workflows/update-ipl.yml`, 19:30 and 07:00 UTC) runs:

```bash
export CRICDATA_API_KEY="..."
venv/bin/python extract_table.py --league active
```

`--league active` builds every cricket league inside its `seasonStart`-`seasonEnd` window from CricketData and every football league in season. For 45 days after a cricket season ends it retries the Cricsheet rebuild until the final is published; if nothing has been published for that season yet, the league table and playoff results so far are published in the meantime. A payload that differs from the published one only in its timestamp is not rewritten, so the workflow commits, builds and deploys only when something changed. It can also be run manually with a league id, `all`, or `active`.

Built to run unattended:

- One league failing (a source down, a changed format, a missing key) is logged as a warning annotation and the other leagues still update. The run fails only if every league fails.
- Downloads are retried, and the workflow caches `.cache/` between runs so a source that is down for a night falls back to its last good copy.
- The data commit is rebased and pushed again if `main` moved during the run.

API keys: only `CRICDATA_API_KEY` (free CricketData plan, 100 calls a day, personal and non-commercial use) for in-season cricket data generation. Without it, those season updates are skipped with a warning; the separate Live Cricket section uses SportScore without a key. Football, MLS, the NWSL, the A-Leagues, NFL, NBA, WNBA, NBL, NHL, MLB and Formula 1 need no key. Keyless sources and their terms: FixtureDownload (credit it), the Jolpica F1 API (Formula 1; 4 requests a second and 500 an hour, cached, credited on the page), the NHL stats API, the MLB Stats API (individual, non-commercial use), ESPN's public scoreboard and table (unofficial; the NBA, WNBA, NBL, MLS, NWSL and A-League playoffs, MLS, NWSL and A-League score checks and football deductions use them, and the page falls back to no title odds if they change) and UEFA.com's match and standings services (unofficial; the European cups, cached, credited on the page).

CricketData series ids: set `sources.cricketdata.seriesId` in the league config once the series is listed (most reliable). Otherwise the generator searches CricketData's series list for the configured `seriesNames` plus the season label. A men's league skips series named "Women's ..." (so the BBL never picks up the WBBL); a league is a women's one when its config sets `"gender": "female"` or names a women's series. The `CRICDATA_SERIES_ID` secret applies only to the default league.

GitHub disables scheduled workflows after 60 days without repository activity. Check that the workflow is enabled under Actions before a season starts.

Rebuild a completed season from Cricsheet (no API key needed):

```bash
venv/bin/python extract_table.py --source cricsheet
```

This downloads `ipl_json.zip` from Cricsheet into `.cache/cricsheet/` and reuses it for six hours. Pass `--cricsheet-archive path/to/ipl_json.zip` to use a local copy. When the archive is cached, the test suite also checks the computed 2026 NRR against the official table.

Generate the latest carousel images and manifest:

```bash
venv/bin/python scripts/create_instagram_carousel.py
```

Run backend/data tests:

```bash
venv/bin/python -m unittest discover -s tests
```

## Frontend Commands

Run from `frontend/ipl-analyzer-frontend`.

```bash
npm run dev
npm test -- --run
npm run build
npm run build:cloudflare
npm run build:github
npm run preview
npm run preview:cloudflare
```

Command meanings:

- `npm run dev`: start the Vite development server at root base `/`.
- `npm test -- --run`: run Vitest once.
- `npm run build`: default production build for Cloudflare Pages root base `/`.
- `npm run build:cloudflare`: explicit Cloudflare Pages root build.
- `npm run build:github`: GitHub Pages build for `/ipl_top4_analysis/`.
- `npm run preview`: preview the current `dist` build.
- `npm run preview:cloudflare`: preview the current Cloudflare/root `dist` build on `127.0.0.1`.

## Deployment Targets

### Cloudflare Pages

This is the preferred root deployment target for the current site.

Project config is in `wrangler.jsonc`:

```json
{
  "name": "ipl-playoff-pulse",
  "pages_build_output_dir": "frontend/ipl-analyzer-frontend/dist",
  "compatibility_date": "2026-05-08"
}
```

Cloudflare Pages build settings, if configuring a Git-connected project:

- Build command: `cd frontend/ipl-analyzer-frontend && npm ci && npm run build:cloudflare`
- Build output directory: `frontend/ipl-analyzer-frontend/dist`
- Production branch: `main`

Automatic deploys: both workflows that deploy GitHub Pages (code merges and data updates) also build the site for the root path and deploy it to the `ipl-playoff-pulse` project, once two repository secrets exist:

- `CLOUDFLARE_API_TOKEN`: a Cloudflare API token with the **Account > Cloudflare Pages > Edit** permission.
- `CLOUDFLARE_ACCOUNT_ID`: the Cloudflare account id (shown by `npx wrangler whoami`).

Without them the Cloudflare steps are skipped; if Cloudflare fails, the step shows a warning and the run still succeeds.

Manual deploy after tests pass (wrangler 4 needs Node 22; `npx wrangler@3` works on Node 20):

```bash
cd frontend/ipl-analyzer-frontend
SITE_URL=https://ipl-playoff-pulse.pages.dev/ npm run build:cloudflare
cd ../..
npx wrangler pages deploy frontend/ipl-analyzer-frontend/dist --project-name ipl-playoff-pulse --branch main
```

No custom domain or DNS records are required for the current deployment. The result should be a Cloudflare-provided `*.pages.dev` URL.

### GitHub Pages

GitHub Pages remains subpath-compatible through `.github/workflows/pages.yml` and `.github/workflows/update-ipl.yml`.

Those workflows build with:

```bash
cd frontend/ipl-analyzer-frontend
npm run build:github
```

## Static Assets And Routing

Cloudflare Pages should serve these files directly from the static build:

- `/`
- `/share.html`
- `/leagues/`: the searchable season directory
- `/cricket/`: covered cricket fixtures and available match details
- `/about/`, `/methodology/`, `/privacy/`, `/advertise/`: standalone trust documents
- `/404.html`: a noindex page for unknown paths
- `/league/<id>/index.html`: one canonical source document per published league
- `/social/og/<id>.png`: its data-derived 1200×630 social preview
- `/manifest.webmanifest` and `/icons/`: installation metadata and app icons
- `/data/ipl-2026.json`
- `/social/instagram-carousel/manifest.json`
- `/social/instagram-carousel/latest-overview.png`
- `/social/instagram-carousel/<latest-date>/slide-*.png`
- `/robots.txt`
- `/sitemap.xml`: home, season directory, cricket, trust and published league pages; both builds advertise the primary Cloudflare origin. `SITE_URL` describes the served deployment and does not change that canonical identity.

The app uses hash links, so no Cloudflare redirects are needed for `#team=RCB`, `#standings`, `#top4`, `#playoffs`, or `#deep-dive`.

The build reads the league index and real payloads to generate every league's HTML and PNG (currently 46 of each), canonical metadata, JSON-LD and sitemap entries. Source HTML includes a visible snapshot with standings, facts, source notices and model notes inside the application root; Formula 1 includes both championship tables. Home, directory and cricket entries also contain readable source HTML. React replaces each source snapshot when it mounts; there is no React SSR or hydration. Legacy root queries redirect to canonical paths in the browser while preserving hashes; use canonical paths when sharing.

Build-only `@resvg/resvg-js` renders previews with the existing Fontsource fonts. The build preloads critical Latin fonts and the canonical page's route, styles and data to shorten request discovery. On root entries, a small helper selects Landing, Hub or an allowlisted league family's route and data hints; it never redirects or fetches other sport families. Canonical and social page URLs use `src/lib/siteIdentity.ts` and the primary Cloudflare origin; GitHub mirror assets and navigation retain their deployment base. Root and league pages link the web manifest for standalone installation with icons; no service worker or offline odds cache is installed. Both the root deployment and GitHub Pages subpath use the same build commands above.

`public/_headers` keeps hashed Vite assets cacheable while giving canonical JSON and latest social assets short freshness windows.

## Future Domain And Ads

When a custom domain is ready:

1. Attach it in Cloudflare Pages.
2. Update `PRIMARY_SITE_URL` in `src/lib/siteIdentity.ts` and any Cloudflare Pages project settings that should reference the new production URL, then rebuild both hosting outputs.
3. Verify canonical URL, `og:url`, `og:image`, `twitter:image`, and JSON-LD on the custom domain.
4. Re-test `/data/ipl-2026.json`, the carousel manifest, latest overview image, and dated carousel PNGs.

For ads later:

- Display ads and direct sponsorships are selected; serving remains off, and no AdSense account or ad loader is configured. Follow [revenue readiness](docs/revenue-readiness.md) before activation.
- Reserve layout space before loading ad units to avoid Cumulative Layout Shift.
- Load ads after primary content and data JSON.
- Keep image dimensions explicit and monitor Core Web Vitals after adding any ad network script.
