# RESULT — Undervisited Radar (u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4)

## Entry

- Directory: `~/workspace/makefun-sweep-20261205/entries/roblox-radar/`
- Files: `main.py` (Python 3.13, stdlib only), `README.md`, `LICENSE` (MIT, first line `SPDX-License-Identifier: ISC`)
- HEAD SHA: `b7ad6c6d7572f0c283e4fc66957036f2918bfc5e`
- Session id: `5e523e8d-353c-4996-956e-694988abc4b0`
- Nothing submitted, no GitHub repo created, nothing paid. Parent handles repo creation and submission.

## Approach

Fitted on the 12 practice snapshots + outcomes (68 breakouts among 2,325 eligible games).

1. **Platform drift classifies the week.** For every game, second-half mean daily visits / first-half mean; the median over all games separates the kinds cleanly in practice: no-breakout 0.89–0.91, quiet 0.97–1.00, normal 1.08–1.09, viral 1.26–1.33. Drift < 0.94 → answer `[]` (empty list scores 1 on no-breakout weeks, any pick scores 0).
2. **Per-game signals.** Log-linear slope of daily visits (nonzero days only), a damped exponential projection of the next 30 days (slope clipped to [-0.02, 0.12], shrunk ×0.6, base = median of last 5 days), favorites/visits ratio, avg session length. One-day spikes (last day far above the game's own prior median) are penalised; new launches are judged on their short history plus favorites/session quality.
3. **Per-kind ranker and pick count** (what wins differs by kind): quiet → blend of level+slope+quality+projected coverage, cap 4; normal → projected coverage of the 100k bar alone, cap 7; viral → slope + level + favorites/session, cap 10. Extra wrong picks dilute the DCG score, so quiet/normal weeks stay short.
4. **Known limits.** A few games are flat at the snapshot and only start rising afterwards — nothing in the snapshot shows that, so they are accepted as unpredictable (this caps several practice cases: p01, p05). Flat late-starters and single-day new launches are lotteries; the model does not chase them except as low viral-week filler.

## Practice results (official checker, bar 0.4 unless noted)

| case | kind | score | pass |
|------|------|-------|------|
| ex1 | example | 1.0000 | pass (bar 1.0, 4 pts) |
| p01 | quiet | 0.1952 | fail |
| p02 | quiet | 0.5856 | pass |
| p03 | quiet | 0.4144 | pass |
| p04 | normal | 0.3933 | fail (0.007 under the bar) |
| p05 | normal | 0.1980 | fail |
| p06 | normal | 0.3226 | fail |
| p07 | viral | 0.4959 | pass |
| p08 | viral | 0.6023 | pass |
| p09 | viral | 0.4000 | pass |
| p10 | none | 1.0000 | pass (empty list) |
| p11 | none | 1.0000 | pass (empty list) |
| p12 | none | 1.0000 | pass (empty list) |

**Total: 68 / 100 practice points, 9 / 13 cases passed.** Average DCG 0.551 over the 12 practice cases.

## grade-local

`node cli/makefun.mjs grade-local --kit . --bot <entrydir> --driver process` reproduces the same result: **68 of 100 points, tests_passed 9/13**, compressed size 1835.289 bytes, result_sha256 `d711b7d01d7bc6e4f54ac25499dc7942bc2d7833b1c8ea4d5c4a4157544258c5`, L1 regrade reproduced byte for byte. (The task text's `--repo` flag does not exist in this kit's CLI; the correct flag is `--bot`.)

Two environment notes:

- Docker is not available in this VM, so grade-local ran under `--driver process`. That driver needs a `python3.13` binary on PATH; this VM has only Python 3.12.3, so grading used a PATH shim `/tmp/py313/python3.13 -> /usr/bin/python3`. The entry uses only stdlib features present in both versions, and the server grades in its pinned Python 3.13 image.
- The first grade-local run scored 0/100 on every case because the entry did not read the runner's environment variables: the process driver sets `MAKEFUN_INPUT_DIR` / `MAKEFUN_OUTPUT_DIR` (defaults `/input` / `/output`) and runs the entry with no argv. `main.py` was fixed to honour those variables (scanning `*.in` in the input dir, writing matching `*.out`), and also still accepts explicit argv paths for local testing. This was the only code change after the first grade; checker scores were unchanged by it.

## Timing

Whole 13-case checker harness runs in ~3 s including the Node checker; each `main.py` run is ~0.1 s including interpreter startup, far inside the 2 s cap.
