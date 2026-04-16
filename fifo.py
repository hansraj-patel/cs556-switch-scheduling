"""Part 1 — FIFO input queueing with Head-of-Line blocking detection."""
from __future__ import annotations

from collections import deque
from dataclasses import dataclass
from io import StringIO

from trace import LAST_ARRIVAL, N_PORTS, Packet, arrivals_by_slot


@dataclass
class FIFOResult:
    service_time: int
    backlog: list[int]
    hol_events: list[tuple[int, int, str, str, int]]
    log: str


def simulate() -> FIFOResult:
    queues: list[deque[Packet]] = [deque() for _ in range(N_PORTS)]
    arrivals = arrivals_by_slot()
    buf = StringIO()
    backlog: list[int] = []
    hol_events: list[tuple[int, int, str, str, int]] = []

    buf.write("FIFO input-queued switch — per-slot trace\n")
    buf.write("Arrivals enter at the start of slot t; one transmission per slot; "
              "tie-break = lowest input index.\n\n")

    t = 0
    while True:
        for p in arrivals.get(t, []):
            queues[p.src].append(p)

        heads: list[Packet | None] = [q[0] if q else None for q in queues]
        contenders: dict[int, list[int]] = {}
        for i, h in enumerate(heads):
            if h is not None:
                contenders.setdefault(h.dst, []).append(i)

        winners: dict[int, Packet] = {}
        used_outputs: set[int] = set()
        for dst in sorted(contenders):
            i = contenders[dst][0]
            winners[i] = heads[i]
            used_outputs.add(dst)

        slot_hol: list[tuple[int, str, str, int]] = []
        for i in range(N_PORTS):
            if i in winners or len(queues[i]) < 2:
                continue
            head = queues[i][0]
            for behind in list(queues[i])[1:]:
                if behind.dst not in used_outputs and behind.dst != head.dst:
                    slot_hol.append((i, head.pid, behind.pid, behind.dst))
                    hol_events.append((t, i, head.pid, behind.pid, behind.dst))
                    break

        sent_packets: list[Packet] = []
        for i, pkt in winners.items():
            queues[i].popleft()
            sent_packets.append(pkt)

        remaining = sum(len(q) for q in queues)
        backlog.append(remaining)

        sent_fmt = ", ".join(
            f"{p.pid}(I{p.src}→O{p.dst})" for p in sorted(sent_packets, key=lambda x: x.src)
        ) or "—"
        hol_fmt = (
            "; ".join(
                f"I{i}: {blocked} blocked behind {head} (O{out} idle)"
                for (i, head, blocked, out) in slot_hol
            )
            or "none"
        )
        contention_fmt = (
            "; ".join(
                f"O{dst}⇐{{{','.join(f'I{i}' for i in ins)}}}"
                for dst, ins in sorted(contenders.items())
                if len(ins) > 1
            )
            or "none"
        )

        buf.write(
            f"t={t:<2d} | arrivals: {len(arrivals.get(t, []))} | "
            f"contention: {contention_fmt} | sent: {sent_fmt} | "
            f"HoL: {hol_fmt} | backlog: {remaining}\n"
        )

        if remaining == 0 and t >= LAST_ARRIVAL:
            service_time = t
            break
        t += 1
        if t > 200:
            raise RuntimeError("FIFO simulation did not terminate — check logic.")

    buf.write(f"\nTotal Service Time (FIFO) = {service_time} slots\n")
    buf.write(f"Total HoL blocking events = {len(hol_events)}\n")

    return FIFOResult(
        service_time=service_time,
        backlog=backlog,
        hol_events=hol_events,
        log=buf.getvalue(),
    )


if __name__ == "__main__":
    r = simulate()
    print(r.log)
