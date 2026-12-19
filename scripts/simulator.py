"""Simulated sensor read and threshold state logic (practice case).

Reads sensor records (Task 1 spec), checks each row, then runs a simple
per-sensor threshold state machine:
  NORMAL -> ALARM  when value >  threshold
  ALARM  -> NORMAL when value <= threshold
Rows that fail the spec are NOT simulated; they are reported with line numbers.
Standard library only.
"""
import csv
import os
import re
from datetime import datetime

FIELDS = ["sample_id", "timestamp", "sensor", "value", "threshold", "status"]
SENSORS = {"voltage", "current", "temperature"}
STATUSES = {"open", "pending", "closed"}
STATES = ("NORMAL", "ALARM")


class InputRejected(Exception):
    pass


def check_row(row):
    errors = []
    if not row.get("sample_id"):
        errors.append("sample_id is empty")
    try:
        datetime.strptime(row.get("timestamp", ""), "%Y-%m-%dT%H:%M:%SZ")
    except ValueError:
        errors.append("timestamp is not ISO 8601 UTC")
    if row.get("sensor") not in SENSORS:
        errors.append(f"sensor '{row.get('sensor')}' not in allowed set")
    for name in ("value", "threshold"):
        raw = row.get(name, "")
        if not re.fullmatch(r"-?\d+", raw or ""):
            errors.append(f"{name} '{raw}' is not an integer")
        elif int(raw) < 0:
            errors.append(f"{name} {raw} is negative")
    if row.get("status") not in STATUSES:
        errors.append(f"status '{row.get('status')}' not in allowed set")
    return errors


def read_records(path):
    """Return (good_rows, rejected) where rejected is [(line_no, [errors])]."""
    with open(path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        if reader.fieldnames != FIELDS:
            raise InputRejected(f"header mismatch: {reader.fieldnames}")
        rows = list(reader)
    if not rows:
        raise InputRejected("no data rows")
    good, rejected = [], []
    for line_no, row in enumerate(rows, start=2):
        errs = check_row(row)
        if errs:
            rejected.append((line_no, errs))
        else:
            good.append(row)
    return good, rejected


def run_simulation(rows):
    """Apply threshold state logic per sensor. Returns list of output dicts."""
    state = {}  # sensor -> current state
    out = []
    for row in rows:
        value, threshold = int(row["value"]), int(row["threshold"])
        new_state = "ALARM" if value > threshold else "NORMAL"
        prev = state.get(row["sensor"])
        if prev is None:
            transition = "INIT"
        elif prev != new_state:
            transition = f"{prev}->{new_state}"
        else:
            transition = ""
        state[row["sensor"]] = new_state
        out.append({**row, "sensor_state": new_state, "transition": transition})
    return out


def write_output(path, rows):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS + ["sensor_state", "transition"])
        w.writeheader()
        w.writerows(rows)


def main():
    import sys
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    src = sys.argv[1] if len(sys.argv) > 1 else os.path.join(root, "data/original/practice-data.csv")
    dst = sys.argv[2] if len(sys.argv) > 2 else os.path.join(root, "data/working/simulator_output.csv")
    try:
        good, rejected = read_records(src)
    except InputRejected as e:
        print(f"REJECTED: {e}")
        return 1
    write_output(dst, run_simulation(good))
    print(f"simulated {len(good)} rows; rejected {len(rejected)} row(s)")
    for line_no, errs in rejected:
        print(f"  line {line_no}: " + "; ".join(errs))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
