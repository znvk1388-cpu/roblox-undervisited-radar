"""Undervisited Radar: rank the Roblox games most likely to pass 100k visits
in the 30 days after a snapshot. Reads one snapshot JSON, writes {"ranked": [...]}.

Method (fitted on the 12 public practice snapshots):
  * Platform drift: for every game, second-half mean daily visits over
    first-half mean; the median over all games separates the week kinds
    cleanly (none ~0.90, quiet ~0.98, normal ~1.08, viral ~1.29).
    Drift below 0.94 means a no-breakout week -> answer [].
  * Per game, a log-linear slope of daily visits (nonzero days only), a
    damped exponential projection of the next 30 days, the favorites
    share and the session length. One-day spikes (last day far above the
    game's own prior median) are penalised; new launches are judged on
    their short history plus favorites/session quality.
  * The ranking score depends on the week kind, because what wins differs:
    quiet weeks reward projected coverage of the 100k bar, normal weeks
    reward the projection alone, viral weeks reward slope + level +
    favorites/session (the platform lift carries many low games).
  * The pick count follows the expected number of breakouts for the kind:
    quiet 4, normal 7, viral 10. Extra wrong picks only dilute the DCG
    score, so quiet/normal weeks stay short.
"""
import json
import math
import os
import statistics
import sys


def log_slope(days):
    pts = [(i, math.log(x)) for i, x in enumerate(days) if x > 0]
    if len(pts) < 2:
        return 0.0
    mx = sum(p[0] for p in pts) / len(pts)
    my = sum(p[1] for p in pts) / len(pts)
    den = sum((p[0] - mx) ** 2 for p in pts)
    if den == 0:
        return 0.0
    return sum((p[0] - mx) * (p[1] - my) for p in pts) / den


def median(xs):
    return statistics.median(xs) if xs else 0.0


def score_game(g):
    d = g["daily_visits"]
    n = len(d)
    v = g["visits"]
    last3 = sum(d[-3:]) / 3.0
    half = n // 2
    prev = sum(d[:half]) / max(1, half)
    cur = sum(d[half:]) / max(1, n - half)
    ratio = cur / max(1.0, prev)
    prior = [x for x in d[:-1] if x > 0]
    spike = d[-1] / max(1.0, median(prior))
    s14 = log_slope(d)
    # Damped exponential projection of the next 30 days' visits.
    growth = max(-0.02, min(0.12, s14)) * 0.6
    base = median(d[-5:]) if growth and n >= 7 else last3
    proj = 0.0
    for t in range(1, 31):
        proj += base * math.exp(growth * t)
    fav = g["favorites"] / max(1, v)
    sess = g["avg_session_min"]
    age = g["days_since_release"]
    cover = math.log(max(0.01, (v + proj) / 100000.0))
    spike_pen = math.log(max(1.0, spike)) if age >= 7 else 0.0
    blend = (0.3 * math.log(last3 + 1) + 15 * s14 + 20 * fav + sess / 10.0
             - spike_pen + 2.1 * cover)
    proj_score = cover
    heu = (math.log(last3 + 1) + 15 * s14 + 20 * fav + sess / 10.0
           - 1.5 * spike_pen)
    return ratio, blend, proj_score, heu


def rank(snapshot):
    games = snapshot["games"]
    ratios = []
    scored = []
    for g in games:
        ratio, blend, proj_score, heu = score_game(g)
        ratios.append(ratio)
        if g["visits"] < 25000:
            scored.append((g["id"], blend, proj_score, heu))
    drift = median(ratios)
    if drift < 0.94 or not scored:
        return []
    if drift < 1.03:      # quiet week: 2-4 breakouts
        key, cap = 1, 4
    elif drift < 1.17:    # normal week: 4-8 breakouts
        key, cap = 2, 7
    else:                 # viral week: 11-18 breakouts
        key, cap = 3, 10
    scored.sort(key=lambda t: (-t[key], t[0]))
    return [t[0] for t in scored[:cap]]


def resolve_paths(argv):
    if len(argv) >= 3:
        return [(argv[1], argv[2])]
    if len(argv) == 2 and os.path.isfile(argv[1]):
        stem = os.path.splitext(os.path.basename(argv[1]))[0]
        return [(argv[1], os.path.join("/output", stem + ".out"))]
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    if os.path.isdir(in_dir):
        names = sorted(f for f in os.listdir(in_dir) if f.endswith(".in"))
        if names:
            return [(os.path.join(in_dir, name),
                     os.path.join(out_dir, name[:-3] + ".out")) for name in names]
    if len(argv) == 2:
        return [(argv[1], argv[1] + ".out")]
    raise SystemExit("no input snapshot found")


def main():
    for in_path, out_path in resolve_paths(sys.argv):
        with open(in_path, encoding="utf-8") as fh:
            snapshot = json.load(fh)
        ranked = rank(snapshot)
        parent = os.path.dirname(out_path)
        if parent:
            os.makedirs(parent, exist_ok=True)
        with open(out_path, "w", encoding="utf-8") as fh:
            json.dump({"ranked": ranked}, fh)
            fh.write("\n")


if __name__ == "__main__":
    main()
