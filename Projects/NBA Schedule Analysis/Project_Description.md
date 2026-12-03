# NBA Schedule Analysis: Rest, Density and Strength of Schedule
---
## Summary
An R analysis of ten NBA seasons (2014-15 to 2023-24), completed as a take-home exercise for a data science role with an NBA team. It measures schedule density, identifies how schedules have changed, provides an interactive tool for reading a team's season, and estimates how many wins each team gained or lost from its schedule. Milwaukee gained the most (+4.1 wins over five seasons) and San Antonio lost the most (−5.0), almost entirely through strength of schedule.

---
## Questions
1. How dense are NBA schedules, and do some teams get more 4-games-in-6-nights stretches than chance would explain?
2. How did one team defend when opponents were on the second night of a back-to-back?
3. How have schedules changed over ten seasons?
4. What do OKC's and Denver's 2024-25 draft schedules look like, and what are OKC's best and hardest stretches?
5. How many wins did each team gain or lose from its schedule, 2019-20 to 2023-24?

---
## Approach
1. **Schedule metrics** with tidyverse window functions: back-to-backs, 3-in-4 and 4-in-6 flags, rest days, and travel distance (haversine) between arenas.
2. **Trend analysis** scaled per 82 games, so shortened seasons compare fairly.
3. **A shuffle (permutation) test** of whether the gap between teams is larger than chance.
4. **An interactive Plotly schedule visualizer**: home and road games on a timeline, with travel distance, results and fatigue flags on hover.
5. **Logistic regression** of game results on team strength, home court, own and opponent rest, and opponent strength. Each team's schedule effect is measured against a league-typical schedule built by resampling league-wide schedule situations.

---
## Results
- **Fatigue:** the second night of a back-to-back cuts the odds of winning by ~23%; facing an opponent on one raises them ~35%. 3-in-4 and 4-in-6 add nothing beyond back-to-backs.
- **Schedule luck:** MIL +4.1 wins, SAS −5.0 over five seasons. Opponent strength explains up to ±4 wins; rest and density at most about ±1.
- **Trends:** back-to-backs fell about 30% by 2018-19, then held steady; two-game series against the same opponent became routine after 2020.
- **OKC 2024-25:** best stretch is a six-game homestand (Nov 8–17); hardest is Nov 25 – Dec 7, with six of seven games on the road.

---
## Revisions (December 2026)
Revisiting the project, I fixed swapped home/away labels in the visualizer (and the schedule brief built on it), rebuilt the schedule-wins baseline so league-wide effects balance to zero, added a significance test, and scaled trends per 82 games. The original answers are kept in the report's revision log.

---
## Tools
R, tidyverse, ggplot2, Plotly, R Markdown, logistic regression

See [README.md](README.md) for figures and the full report.
