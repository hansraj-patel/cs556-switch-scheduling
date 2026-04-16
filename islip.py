"""Part 3 — VOQ with the iSLIP scheduling algorithm.

Each slot runs up to N iterations of Request → Grant → Accept:

  Request: every unmatched input with a non-empty VOQ[i][j] requests output j
           (provided j is not yet matched this slot).
  Grant:   each unmatched output j grants the requesting input nearest to its
           round-robin pointer grant_ptr[j] (searching in modulo-N order).
  Accept:  each unmatched input i accepts the granting output nearest to its
           round-robin pointer accept_ptr[i].

Pointer rule (per the assignment): "Pointers only increment (modulo 3) to one
position beyond the accepted port." We therefore advance grant_ptr[j] and
accept_ptr[i] to (i+1) mod N and (j+1) mod N respectively on every successful
accept, regardless of iteration. This differs from McKeown's original iSLIP
which only advances on first-iteration matches; we note this in the report.
"""
from __future__ import annotations

from dataclasses import dataclass
from io import StringIO

from trace import LAST_ARRIVAL, N_PORTS, Packet, arrivals_by_slot


@dataclass
class ISLIPResult:
    service_time: int
    backlog: list[int]
    sent_by_slot: list[list[Packet]]
    log: str


def _rr_pick(start: int, candidates: set[int]) -> int:
    """Return the element of `candidates` closest to `start` in modulo-N order."""
    for k in range(N_PORTS):
        c = (start + k) % N_PORTS
        if c in candidates:
            return c
    raise ValueError("empty candidate set")


def simulate() -> ISLIPResult:
    voq: list[list[list[Packet]]] = [
        [[] for _ in range(N_PORTS)] for _ in range(N_PORTS)
    ]
    grant_ptr = [0] * N_PORTS   # one per output
    accept_ptr = [0] * N_PORTS  # one per input
    arrivals = arrivals_by_slot()

    buf = StringIO()
    buf.write("iSLIP — VOQ with iterative Request/Grant/Accept, round-robin pointers\n")
    buf.write("Pointer rule: advance on every successful accept (assignment wording).\n\n")

    backlog: list[int] = []
    sent_by_slot: list[list[Packet]] = []
    t = 0

    while True:
        for p in arrivals.get(t, []):
            voq[p.src][p.dst].append(p)

        matched_input: dict[int, int] = {}
        matched_output: dict[int, int] = {}

        for it in range(1, N_PORTS + 1):
            # REQUEST
            requests: list[set[int]] = [set() for _ in range(N_PORTS)]  # requests[j] = {i,...}
            for i in range(N_PORTS):
                if i in matched_input:
                    continue
                for j in range(N_PORTS):
                    if j in matched_output:
                        continue
                    if voq[i][j]:
                        requests[j].add(i)

            # GRANT
            grants: dict[int, int] = {}  # j -> i
            for j in range(N_PORTS):
                if j in matched_output or not requests[j]:
                    continue
                grants[j] = _rr_pick(grant_ptr[j], requests[j])

            if not grants:
                break

            # ACCEPT
            new_matches: list[tuple[int, int]] = []
            grants_by_input: dict[int, set[int]] = {}
            for j, i in grants.items():
                grants_by_input.setdefault(i, set()).add(j)
            for i, js in grants_by_input.items():
                if i in matched_input:
                    continue
                chosen_j = _rr_pick(accept_ptr[i], js)
                new_matches.append((i, chosen_j))

            if not new_matches:
                break

            buf.write(f"   iter {it}: requests={_fmt_requests(requests)}  "
                      f"grants={_fmt_grants(grants)}  accepts={_fmt_accepts(new_matches)}\n")

            for (i, j) in new_matches:
                matched_input[i] = j
                matched_output[j] = i
                grant_ptr[j] = (i + 1) % N_PORTS
                accept_ptr[i] = (j + 1) % N_PORTS

        sent: list[Packet] = []
        for i, j in matched_input.items():
            sent.append(voq[i][j].pop(0))
        sent_by_slot.append(sent)

        remaining = sum(len(voq[i][j]) for i in range(N_PORTS) for j in range(N_PORTS))
        backlog.append(remaining)

        sent_fmt = ", ".join(
            f"{p.pid}(I{p.src}→O{p.dst})" for p in sorted(sent, key=lambda x: x.src)
        ) or "—"
        buf.write(
            f"t={t:<2d} | grant_ptr={grant_ptr} accept_ptr={accept_ptr} | "
            f"sent: {sent_fmt} | backlog: {remaining}\n\n"
        )

        if remaining == 0 and t >= LAST_ARRIVAL:
            service_time = t
            break
        t += 1
        if t > 200:
            raise RuntimeError("iSLIP did not terminate.")

    buf.write(f"Total Service Time (iSLIP) = {service_time} slots\n")

    return ISLIPResult(
        service_time=service_time,
        backlog=backlog,
        sent_by_slot=sent_by_slot,
        log=buf.getvalue(),
    )


def _fmt_requests(requests: list[set[int]]) -> str:
    parts = []
    for j, ins in enumerate(requests):
        if ins:
            parts.append(f"O{j}←{{{','.join(f'I{i}' for i in sorted(ins))}}}")
    return "[" + ", ".join(parts) + "]" if parts else "[]"


def _fmt_grants(grants: dict[int, int]) -> str:
    if not grants:
        return "[]"
    return "[" + ", ".join(f"O{j}→I{i}" for j, i in sorted(grants.items())) + "]"


def _fmt_accepts(accepts: list[tuple[int, int]]) -> str:
    if not accepts:
        return "[]"
    return "[" + ", ".join(f"I{i}→O{j}" for i, j in sorted(accepts)) + "]"


if __name__ == "__main__":
    r = simulate()
    print(r.log)
