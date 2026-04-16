# CS 556 — Network Switch Scheduling Simulation

Simulates three scheduling disciplines on a fixed 18-packet trace for a
3×3 crossbar switch:

| Part | File | Result (total service time) |
|-----:|:-----|:---------------------------:|
| 1 | `fifo.py` — FIFO input queueing, HoL detection | **10 slots** |
| 2 | `voq_optimal.py` — VOQ + exhaustive bipartite-matching search | **6 slots** |
| 3 | `islip.py` — VOQ + iterative round-robin iSLIP | **7 slots** |
| 4 | `visualize.py` — matplotlib bar + line charts | `report/*.pdf` |
| 5 | `report/report.tex` — final written report | `report/report.pdf` |

## Layout

```
assignment/
├── trace.py              shared Packet dataclass + 18-row trace
├── fifo.py               Part 1
├── voq_optimal.py        Part 2
├── islip.py              Part 3
├── visualize.py          Part 4 (reads outputs/summary.json)
├── run_all.py            driver — runs 1→2→3 and writes outputs/
├── requirements.txt
├── outputs/
│   ├── fifo.log          per-slot trace + HoL events
│   ├── voq_optimal.log   per-slot matching sequence
│   ├── islip.log         per-slot arbiter state + accepts
│   └── summary.json      { service_time, backlog[], … } per algorithm
└── report/
    ├── report.tex        LaTeX source
    ├── graph1_service_time.pdf
    ├── graph2_backlog.pdf
    └── report.pdf        final compiled report
```

## How to reproduce

```bash
# 1. Python deps (matplotlib only — stdlib otherwise)
python3 -m venv .venv
./.venv/bin/pip install -r requirements.txt

# 2. Run all three simulations + write outputs/
./.venv/bin/python run_all.py

# 3. Generate the two charts (reads outputs/summary.json)
./.venv/bin/python visualize.py

# 4. Compile the LaTeX report (tectonic fetches missing packages automatically)
tectonic report/report.tex
```

Individual modules can also be run directly:

```bash
./.venv/bin/python fifo.py
./.venv/bin/python voq_optimal.py
./.venv/bin/python islip.py
```

Each module writes its per-slot trace to stdout when run directly.

## Assumptions and conventions

* **Intra-slot ordering.** Arrivals occur at the start of slot `t`; the
  scheduler then selects a matching and transmits. A packet may therefore
  be transmitted in the slot in which it arrived (consistent with
  assignment wording ``Processing and switching take exactly 1 time slot'').
* **Service time definition.** We report `service_time = t`, where `t` is
  the slot during which the switch became empty (last transmission
  occurred). The first slot with zero activity and zero backlog is
  therefore `service_time + 1`.
* **FIFO tie-break.** Lowest input index wins (per assignment).
* **iSLIP pointer rule.** Pointers `g_j`, `a_i` advance to
  `(accepted_port + 1) mod N` on every successful accept, following the
  assignment text literally. Note: this differs from McKeown (1999) which
  advances pointers only on matches made in iteration 1; see §3 of the
  report for discussion.

## Verification

Summary printed by `run_all.py`:

```
FIFO:         service_time = 10, HoL events = 4
VOQ-Optimal:  service_time = 6
iSLIP:        service_time = 7
```

The theoretical lower bound for this trace is `ceil(18 / 3) = 6` slots
(set by the number of packets destined for each output). VOQ-optimal
matches the bound; iSLIP is within one slot; FIFO pays a 4-slot penalty
from HoL blocking (4 logged events).
