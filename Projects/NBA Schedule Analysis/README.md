# NBA Schedule Analysis: Rest, Density and Strength of Schedule

An R analysis of ten seasons of NBA schedules (2014-15 to 2023-24): how dense schedules are, how they've changed, an interactive tool for reading a team's season, and a model of how many wins each team gained or lost from its schedule.

Completed in **October 2025** as a take-home exercise for a data science role with an NBA team, and **revised in December 2026** (see [What I changed](#what-i-changed-after-submission)).

**Full report:** [`docs/nba_schedule_analysis.html`](docs/nba_schedule_analysis.html) (download and open in a browser for the interactive charts) · **Source:** [`analysis/nba_schedule_analysis.Rmd`](analysis/nba_schedule_analysis.Rmd)

---

## Key findings

| Question | Finding |
| --- | --- |
| How many wins did the schedule give or take, 2019-20 to 2023-24? | **Milwaukee +4.1 wins** (most helped), **San Antonio −5.0** (most hurt). Strength of schedule drives almost all of it; rest and density move teams by about ±1 win at most. |
| What does fatigue cost? | Playing the **second night of a back-to-back cuts the odds of winning by ~23%**; facing an opponent on one raises them ~35%. 3-in-4 and 4-in-6 add nothing once back-to-backs are accounted for. |
| How have schedules changed? | Back-to-backs fell **about 30%** (19.3 → 13.3 per team) by 2018-19 and have been flat since; **two-game series against the same opponent** went from 10–21 a season to 38–91. |
| Do some teams get denser schedules? | CHA averaged the most 4-in-6 stretches (28.1 per season) and NYK the fewest (22.2), but a shuffle test puts that gap at the edge of chance (p ≈ 0.06). |
| What does OKC's 2024-25 draft schedule look like? | Best stretch: a **six-game homestand Nov 8–17**. Hardest: **Nov 25 – Dec 7, six of seven games on the road**, including a ~3,100-mile West Coast trip. |

## Wins gained or lost from the schedule

![Schedule wins by team](docs/figures/schedule_wins.png)

**Method.** A logistic regression predicts each game's result from team strength, home court, the team's own rest (back-to-back, 3-in-4, 4-in-6), whether the opponent was on a back-to-back, and opponent strength. Each team's schedule effect is its expected wins with its actual schedule minus its expected wins with a **league-typical schedule**: every game's schedule situation is replaced by 300 random draws from that season's league-wide games, with the team's own strength and home/away held fixed.

The league-wide total is close to zero, as it should be: one team's easy schedule is another's hard one. The six most-helped teams all play in the East, and six of the eight most-hurt play in the West, consistent with the West being the stronger conference over this period.

## How schedules have changed

![Back-to-back trend](docs/figures/b2b_trend.png)

![Two-game series against the same opponent](docs/figures/same_opponent_series.png)

## Schedule visualizer

An interactive Plotly tool (in the full report) puts every game on a timeline: home games on one row and road games on the other. Marker size shows travel distance, shape shows win or loss, and a thick outline marks a back-to-back. Hovering shows the opponent, rest days, miles travelled and schedule flags. A static version for OKC's 2024-25 draft:

![OKC 2024-25 schedule](docs/figures/okc_schedule.png)

## What I changed after submission

Revisiting this work, I found and fixed two errors and tightened two answers. The full before/after table is in the report's revision log.

| Change | Why |
| --- | --- |
| **Fixed home/away labels** in the schedule visualizer | The data codes home as `home = 1`; the original plot had home and road swapped |
| **Rewrote the OKC schedule brief** | It followed from the swapped labels (the "long home stretch" was actually a road trip); now built from the corrected schedule, with travel miles added |
| **Rebuilt the schedule-wins baseline** | The original compared each team with a schedule containing no back-to-backs at all, so 29 of 30 teams appeared "hurt" (original answer: DET +2.2, LAC −9.8). The new baseline is the league-wide distribution of schedule situations; opponent back-to-backs were added. |
| **Tested the CHA–NYK gap** | The original called it "not due to chance" without a test; a shuffle test shows it is borderline |
| **Scaled trends per 82 games; replaced absolute paths** | Shortened seasons distorted raw counts; the report now runs on any machine |

Answers to the simpler counting questions (4-in-6 counts and Brooklyn's defensive eFG%) were unchanged.

## Data

The data (game schedules, a 2024-25 schedule draft for two teams, arena locations and team box scores) was provided by the team for the exercise and **is not included** in this repository. See [`data/README.md`](data/README.md) for the expected files and columns. The questions are summarized in my own words.

## How to run

```r
install.packages(c("tidyverse", "plotly", "rmarkdown"))
rmarkdown::render("analysis/nba_schedule_analysis.Rmd", output_dir = "docs")
```

Place the four data files in `data/` first. Rendering takes about a minute.

## Project structure

```
├── analysis/nba_schedule_analysis.Rmd   # full analysis (revised)
├── docs/
│   ├── nba_schedule_analysis.html       # rendered report with interactive charts
│   └── figures/                         # README figures (generated by the report)
├── data/README.md                       # data description (data files not included)
└── Project_Description.md
```

## Tools

R · tidyverse (dplyr, tidyr, ggplot2) · Plotly · R Markdown · logistic regression (glm)

*AI assistance (Claude) was used during the original project for code review, debugging and plot formatting, as disclosed in the original submission.*
