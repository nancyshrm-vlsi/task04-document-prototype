"""Validate the prototype: pipeline behaviour, and documentation vs code.

Writes validation/validation-results.csv (template format).
"""
import csv
import os
import re
import sys
from datetime import datetime, timedelta

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import checks  # noqa: E402
import pipeline  # noqa: E402
import simulator as base  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ORIG = os.path.join(ROOT, "data/original/practice-data.csv")
DICT = os.path.join(ROOT, "data/original/data-dictionary.csv")
DOC = os.path.join(ROOT, "docs/prototype.md")
EMPTY = os.path.join(ROOT, "data/synthetic/empty_input.csv")
RANGE = os.path.join(ROOT, "data/synthetic/out_of_range.csv")
MISSING = os.path.join(ROOT, "data/synthetic/missing_sample.csv")
OUT = os.path.join(ROOT, "data/working/prototype_output.csv")


def expected_from_raw():
    with open(ORIG, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    return len(rows)


def main():
    results = []

    # T01 normal: full pipeline runs, every row reaches the output
    n = expected_from_raw()
    r = pipeline.run(ORIG, OUT)
    with open(OUT, newline="", encoding="utf-8") as f:
        out_n = sum(1 for _ in csv.DictReader(f))
    ok1 = r["accepted"] == n and out_n == n and not r["flagged"] and not r["gaps"]
    results.append(("T01", "Normal input through full pipeline (practice-data.csv)",
                    f"{n} rows reach output; 0 flagged; 0 gaps",
                    f"{r['accepted']} accepted; {out_n} rows in output; {len(r['flagged'])} flagged; {len(r['gaps'])} gaps",
                    ok1, "data/working/prototype_output.csv"))

    # T02 empty input: stage 1 rejects, nothing downstream runs
    try:
        pipeline.run(EMPTY, os.path.join(ROOT, "data/working/_unused.csv"))
        ok2, obs2 = False, "ran to completion"
    except base.InputRejected as e:
        obs2 = f"rejected at stage 1: {e}"
        ok2 = str(e) == "no data rows" and not os.path.exists(os.path.join(ROOT, "data/working/_unused.csv"))
    results.append(("T02", "Empty input (header only, synthetic)",
                    "Rejected at stage 1 with 'no data rows'; no output file written",
                    obs2, ok2, "data/synthetic/empty_input.csv"))

    # T03 constraint violation: documented range flags lines 2 and 3
    acc3, flg3, _ = checks.load(RANGE)
    lines = [ln for ln, _ in flg3]
    ok3 = lines == [2, 3] and [a["sample_id"] for a in acc3] == ["SYN-0003"]
    results.append(("T03", "Out-of-range values (synthetic: value 150, threshold -3)",
                    "Lines 2 and 3 flagged; only SYN-0003 accepted",
                    f"flagged lines {lines}; accepted {[a['sample_id'] for a in acc3]}",
                    ok3, "data/synthetic/out_of_range.csv"))

    # T04 documentation matches code: fields, range, cadence
    with open(DOC, encoding="utf-8") as f:
        doc = f.read()
    with open(DICT, newline="", encoding="utf-8") as f:
        dict_fields = [row["field"] for row in csv.DictReader(f)]
    doc_has_fields = "sample_id,timestamp,sensor,value,threshold,status" in doc
    doc_range = re.search(r"0 to (\d+)", doc)
    doc_cadence = re.search(r"\*\*(\d+) hour\*\*", doc)
    code_fields_ok = base.FIELDS == dict_fields
    code_range_ok = doc_range is not None and checks.VALUE_RANGE == (0, int(doc_range.group(1)))
    code_cadence_ok = doc_cadence is not None and checks.CADENCE == timedelta(hours=int(doc_cadence.group(1)))
    ok4 = doc_has_fields and code_fields_ok and code_range_ok and code_cadence_ok
    results.append(("T04", "Documentation matches code (fields, range 0..100, 1-hour cadence)",
                    "Doc field list = data dictionary = code; doc range and cadence = code constants",
                    f"fields match: {doc_has_fields and code_fields_ok}; range match: {code_range_ok}; cadence match: {code_cadence_ok}",
                    ok4, "docs/prototype.md"))

    path = os.path.join(ROOT, "validation/validation-results.csv")
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["test_id", "test_case", "expected", "observed", "pass_fail", "evidence"])
        for tid, case, exp, obs, ok, ev in results:
            w.writerow([tid, case, exp, obs, "PASS" if ok else "FAIL", ev])
            print(f"{tid} {'PASS' if ok else 'FAIL'} | {obs}")


if __name__ == "__main__":
    main()
