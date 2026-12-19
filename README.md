# Task 04: Document prototype (Sensor monitor, simulated)

Simulated practice case. No physical hardware, no real sensors, no deployment.
Builds on Task 03: the stage code (`simulator.py`, `checks.py`) is carried over unchanged.

## Contents
- `docs/prototype.md`: prototype documentation. Virtual wiring (data flow and stage interfaces), assumptions, limitations, workflow.
- `scripts/pipeline.py`: runs the four stages on a CSV file and writes the output.
- `scripts/run_validation.py`: runs T01 to T04 and writes `validation/validation-results.csv`.
- `scripts/simulator.py`, `scripts/checks.py`: stage code from Tasks 2 and 3.
- `data/original/`: unchanged copies of the supplied inputs.
- `data/working/prototype_output.csv`: working output.
- `data/synthetic/`: synthetic test inputs (empty file, missing sample, out-of-range values).

## Workflow (original to output)
1. Keep the original input in `data/original/` (unchanged).
2. `python3 scripts/pipeline.py` reads it and writes `data/working/prototype_output.csv`.
3. `python3 scripts/run_validation.py` runs the test cases and checks the documentation against the code.

## Reproduce
```
python3 scripts/run_validation.py
python3 scripts/pipeline.py      # optional: run the pipeline on the original input
```
Python 3 standard library only. Expected: T01 to T04 all PASS.

## Validation summary
| ID | Case | Expected | Result |
|---|---|---|---|
| T01 | Normal input through full pipeline | 24 rows reach output; 0 flagged; 0 gaps | PASS |
| T02 | Empty input (header only) | Rejected at stage 1; no output written | PASS |
| T03 | Out-of-range values | Lines 2 and 3 flagged; only SYN-0003 accepted | PASS |
| T04 | Documentation matches code | Field list, range 0..100 and 1-hour cadence match | PASS |

## Changes from the original input
- None to the data. Synthetic files come from Task 3 (copied unchanged).

## Assumptions and limitations
See `docs/prototype.md`, sections 2 and 3. The main ones:
- Valid range 0 to 100 and 1-hour cadence are assumptions, not from the data dictionary.
- No physical deployment; "virtual wiring" means software interfaces between stages only.
- Four test cases, on a 24-row practice file.
