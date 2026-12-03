# Data (not included)

The data was provided by an NBA team for a hiring exercise and isn't redistributed here. To re-run the analysis, place these four files in this folder:

| File | Rows | Contents |
| --- | --- | --- |
| `schedule.csv` | one per team per game | `season, gamedate, team, opponent, home, win` for every regular-season game, 2014-15 to 2023-24 |
| `schedule_24_partial.csv` | 160 | The same columns for an 80-game draft of OKC's and DEN's 2024-25 schedules (two mid-December games held out for the NBA Cup) |
| `locations.csv` | 30 | `team, latitude, longitude, timezone` of each home arena |
| `team_game_data.csv` | one per team per game | Box-score counting stats from the offensive team's perspective (`off_team`, `def_team`, `fg2made`, `fg3made`, `fgattempted`, …) |

Conventions: `season` is the year the season started (2023 = 2023-24); `home = 1` means the team played at home.

The report checks for these files and stops with a message if any are missing.
