"""Missing-sample and out-of-range checks for the sensor monitor practice data.

Builds on the Task 2 simulator (scripts/simulator.py): same six-field spec,
plus two checks added here:
  * out-of-range: value and threshold must be in VALUE_RANGE (ASSUMED 0..100;
    the data dictionary gives no range, see README)
  * missing samples: consecutive timestamps should be CADENCE apart (ASSUMED
    1 hour, from the practice data); a larger gap means samples are missing.
Standard library only.
"""
import csv
from datetime import datetime, timedelta

import simulator as base

VALUE_RANGE = (0, 100)   # ASSUMPTION: not stated in the data dictionary
CADENCE = timedelta(hours=1)  # ASSUMPTION: observed in practice-data.csv


def range_errors(row):
    errs = []
    lo, hi = VALUE_RANGE
    for name in ("value", "threshold"):
        v = int(row[name])
        if not lo <= v <= hi:
            errs.append(f"{name} {v} outside {lo}..{hi}")
    return errs


def load(path):
    """Return (accepted, flagged, gaps). flagged = [(line, errors)].

    Raises simulator.InputRejected for an empty or badly-headed file.
    """
    base.read_records(path)  # header and empty-file checks (raises)
    with open(path, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    accepted, flagged = [], []
    for line_no, row in enumerate(rows, start=2):  # line 1 is the header
        errs = base.check_row(row) or range_errors(row)
        if errs:
            flagged.append((line_no, errs))
        else:
            accepted.append(row)
    return accepted, flagged, find_gaps(accepted)


def find_gaps(rows):
    """Return [(prev_id, next_id, missing_count)] where timestamps skip samples."""
    gaps = []
    times = [(datetime.strptime(r["timestamp"], "%Y-%m-%dT%H:%M:%SZ"), r["sample_id"]) for r in rows]
    for (t1, id1), (t2, id2) in zip(times, times[1:]):
        delta = t2 - t1
        if delta > CADENCE:
            gaps.append((id1, id2, int(delta / CADENCE) - 1))
    return gaps


def write_checked(path, rows):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=base.FIELDS + ["check"])
        w.writeheader()
        for r in rows:
            w.writerow({**r, "check": "OK"})
