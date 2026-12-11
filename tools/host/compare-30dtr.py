#!/usr/bin/env python3
"""Would a 30-day temperature recorder (30DTR) have raised a heat alarm on a scenario?

Rule from Anderson et al., GHTC 2014: high alarm if the temperature stays above
8 C for more than 8 hours; low alarm below -0.5 C for more than 1 hour.
Readings are held until the next row (same sample-and-hold the guard uses);
blank rows (sensor lost) break the run. Usage: compare-30dtr.py scenario.csv...
"""
import csv, sys

HIGH_MC, HIGH_MS = 8000, 8 * 3600_000
LOW_MC, LOW_MS = -500, 3600_000


def longest_runs(rows):
    """Longest continuous ms above HIGH_MC and below LOW_MC."""
    best_hi = best_lo = 0
    hi_start = lo_start = None
    for (t, v), (t_next, _) in zip(rows, rows[1:] + [(rows[-1][0], None)]):
        hi_start = (hi_start if hi_start is not None else t) if v is not None and v > HIGH_MC else None
        lo_start = (lo_start if lo_start is not None else t) if v is not None and v < LOW_MC else None
        if hi_start is not None: best_hi = max(best_hi, t_next - hi_start)
        if lo_start is not None: best_lo = max(best_lo, t_next - lo_start)
    return best_hi, best_lo


def load(path):
    with open(path, newline="") as f:
        return [(int(r["t_ms"]), int(r["temp_mc"]) if r["temp_mc"] else None) for r in csv.DictReader(f)]


# self-check: 9 h at 9 C must alarm, 2 h must not
assert longest_runs([(0, 9000), (9 * 3600_000, 5000)])[0] > HIGH_MS
assert longest_runs([(0, 9000), (2 * 3600_000, 5000)])[0] < HIGH_MS

if __name__ == "__main__":
    for path in sys.argv[1:]:
        hi, lo = longest_runs(load(path))
        print(f"{path}: longest above 8 C = {hi/60000:.0f} min -> 30DTR heat alarm: "
              f"{'YES' if hi > HIGH_MS else 'no'}; below -0.5 C = {lo/60000:.0f} min -> freeze alarm: "
              f"{'YES' if lo > LOW_MS else 'no'}")
