"""Virtual pipeline for the sensor monitor prototype (no hardware).

Stage 1  read      simulator.read_records      file -> rows (rejects empty/bad header)
Stage 2  check     simulator.check_row,        rows -> accepted rows + flagged lines
                   checks.range_errors, checks.find_gaps
Stage 3  state     simulator.run_simulation    accepted rows -> sensor_state, transition
Stage 4  write     simulator.write_output      -> data/working/*.csv
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import checks  # noqa: E402
import simulator as base  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def run(src, dst):
    """Run all stages. Returns dict with counts, gaps and flagged lines."""
    accepted, flagged, gaps = checks.load(src)  # stage 1 + 2 (raises on empty input)
    out = base.run_simulation(accepted)          # stage 3
    base.write_output(dst, out)                  # stage 4
    return {"accepted": len(accepted), "flagged": [ln for ln, _ in flagged],
            "gaps": gaps, "out_path": dst, "out_rows": len(out)}


if __name__ == "__main__":
    src = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "data/original/practice-data.csv")
    dst = sys.argv[2] if len(sys.argv) > 2 else os.path.join(ROOT, "data/working/prototype_output.csv")
    try:
        r = run(src, dst)
        print(f"accepted {r['accepted']}, flagged lines {r['flagged']}, gaps {r['gaps']}, wrote {r['out_path']}")
    except base.InputRejected as e:
        print(f"REJECTED at stage 1: {e}")
        raise SystemExit(1)
