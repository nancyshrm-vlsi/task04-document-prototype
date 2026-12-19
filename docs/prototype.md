# Prototype Documentation: Virtual Sensor Monitor

Simulated practice case. No physical hardware, no real sensors, no deployment.

## 1. Virtual wiring (data flow)

```
[practice-data.csv]            (input file, 6 fields, one row per hour)
        |
        v  Stage 1: read       simulator.read_records
        |   - header must match: sample_id,timestamp,sensor,value,threshold,status
        |   - zero data rows -> REJECTED ("no data rows"), pipeline stops
        v
  Stage 2: check              simulator.check_row + checks.range_errors
        |   - field rules (Task 1 spec): IDs, ISO-8601 UTC timestamps,
        |     sensor set, status set, integer value/threshold
        |   - range rule: value and threshold in 0..100 (assumption)
        |   - failing rows are FLAGGED by line number, not simulated, not filled
        v
  Stage 2b: gaps               checks.find_gaps
        |   - consecutive timestamps should be 1 hour apart (assumption)
        |   - a larger gap is reported as missing samples
        v
  Stage 3: state logic         simulator.run_simulation
        |   - per sensor: NORMAL -> ALARM when value > threshold,
        |     ALARM -> NORMAL when value <= threshold; first reading = INIT
        v
  Stage 4: write               simulator.write_output
        |
        v
[data/working/prototype_output.csv]   (accepted rows + sensor_state + transition)
```

### Interface between stages

| From -> To | Carried data | Format |
|---|---|---|
| file -> Stage 1 | raw records | CSV, UTF-8, header row |
| Stage 1 -> Stage 2 | records as dict per row | field name -> text |
| Stage 2 -> Stage 3 | accepted rows only | same six fields |
| Stage 3 -> Stage 4 | rows + state + transition | six fields + `sensor_state`, `transition` |
| Stage 2 -> report | flagged line numbers, missing-sample gaps | line numbers, (prev ID, next ID, count) |

"Virtual wiring" here means these software interfaces only. Nothing is wired to a real sensor, bus or actuator.

## 2. Assumptions (not in the supplied data dictionary)
- Valid range for `value` and `threshold` is **0 to 100**.
- Sample cadence is **1 hour**.
- `status` (open / pending / closed) is a workflow field. It is not sensor state and is not used by the state logic.
- Units of `value` and `threshold` are unknown and treated as unitless.

## 3. Limitations
- No physical deployment: the prototype runs on files only.
- No real-time behavior, timing or sampling jitter.
- State logic is a two-state comparison: no hysteresis, debounce or time windows.
- Range and cadence are assumptions, not measured sensor specs.
- Missing samples are found only from timestamp gaps. A blank field is caught by the spec check, not as a gap.
- Test coverage is 4 cases on a 24-row practice file.

## 4. Original-to-output workflow
1. Keep the original input in `data/original/` (unchanged).
2. Run `python3 scripts/pipeline.py` (default paths). It writes `data/working/prototype_output.csv`.
3. Run `python3 scripts/run_validation.py`. It checks the prototype against this document and records `validation/validation-results.csv`.
