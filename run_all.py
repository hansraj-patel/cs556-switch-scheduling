"""Driver — run all three simulators, write logs and summary.json."""
from __future__ import annotations

import json
from pathlib import Path

import fifo
import voq_optimal
import islip


ROOT = Path(__file__).parent
OUT = ROOT / "outputs"


def main() -> None:
    OUT.mkdir(exist_ok=True)

    f = fifo.simulate()
    (OUT / "fifo.log").write_text(f.log)

    v = voq_optimal.simulate()
    (OUT / "voq_optimal.log").write_text(v.log)

    i = islip.simulate()
    (OUT / "islip.log").write_text(i.log)

    summary = {
        "fifo": {
            "service_time": f.service_time,
            "backlog": f.backlog,
            "hol_events": len(f.hol_events),
            "hol_details": [
                {"t": t, "input": inp, "head": h, "blocked": b, "idle_output": o}
                for (t, inp, h, b, o) in f.hol_events
            ],
        },
        "voq_optimal": {
            "service_time": v.service_time,
            "backlog": v.backlog,
            "schedule": [[list(pair) for pair in m] for m in v.schedule],
        },
        "islip": {
            "service_time": i.service_time,
            "backlog": i.backlog,
        },
    }
    (OUT / "summary.json").write_text(json.dumps(summary, indent=2))

    print("=== Summary ===")
    print(f"FIFO:         service_time = {f.service_time}, HoL events = {len(f.hol_events)}")
    print(f"VOQ-Optimal:  service_time = {v.service_time}")
    print(f"iSLIP:        service_time = {i.service_time}")
    print(f"Logs + summary.json written to {OUT}")


if __name__ == "__main__":
    main()
