# Undervisited Radar

A forecaster that ranks the Roblox games most likely to pass 100,000 total visits within 30 days of a snapshot. It first measures platform drift — the median over all games of second-half over first-half mean daily visits — which cleanly separates no-breakout weeks (~0.90, answer empty), quiet weeks (~0.98), normal weeks (~1.08) and viral weeks (~1.29). Each eligible game (under 25,000 visits) is then scored from its log-linear daily-visits slope, a damped exponential projection of its next 30 days, its favorites share and its session length, with a penalty for one-day spikes that fade; the ranking score and the number of picks (quiet 4, normal 7, viral 10) depend on the week kind, because coverage of the 100k bar wins quiet weeks while slope and staying power win viral ones. On the 12 public practice snapshots it passes 8 of 13 cases at the 0.4 bar (68/100 practice points), including all three no-breakout weeks with an empty list.

## Run

```sh
python3 main.py <snapshot.in> <answer.out>
```

With no arguments it reads the single `*.in` file under `/input` and writes the matching `.out` under `/output`, as the grader does. Python 3.13, standard library only; each case runs in well under a second.
