"""Part 2 — Virtual Output Queuing with exhaustive search for the optimal
(minimum-service-time) schedule.

At each time slot the scheduler must choose a valid bipartite matching M ⊆
{(i,j) : VOQ[i][j] non-empty} such that no input or output appears more
than once. We enumerate all such matchings (including the empty one, which
becomes useful only when all VOQs are empty) and take a DFS over time with
branch-and-bound by a lower bound (ceil(packets_left / N) slots remaining)
to compute the schedule with minimum total service time.
"""
from __future__ import annotations

from dataclasses import dataclass
from io import StringIO
from math import ceil

from trace import LAST_ARRIVAL, N_PORTS, TRACE, Packet, arrivals_by_slot


Matching = tuple[tuple[int, int], ...]


def enumerate_matchings(non_empty: list[list[bool]]) -> list[Matching]:
    """All valid bipartite matchings (i,j) using only (i,j) with packets.

    Includes the empty matching, which we strip at the call site unless the
    VOQs are truly empty (idle slot waiting on future arrivals).
    """
    results: list[Matching] = []
    N = N_PORTS

    def rec(inp: int, used_out: int, current: list[tuple[int, int]]) -> None:
        if inp == N:
            results.append(tuple(current))
            return
        rec(inp + 1, used_out, current)
        for j in range(N):
            if non_empty[inp][j] and not (used_out >> j) & 1:
                current.append((inp, j))
                rec(inp + 1, used_out | (1 << j), current)
                current.pop()

    rec(0, 0, [])
    return results


@dataclass
class VOQResult:
    service_time: int
    backlog: list[int]
    schedule: list[Matching]
    sent_by_slot: list[list[Packet]]
    log: str


def simulate() -> VOQResult:
    arrivals = arrivals_by_slot()

    # voq lengths as a mutable state vector (we work with lengths, not packet
    # identities, for memoisation; sent-packet identities reconstructed later
    # from the schedule by replaying in order).
    initial_lengths = [[0] * N_PORTS for _ in range(N_PORTS)]

    best = {"service_time": 10**9, "schedule": []}

    memo: dict[tuple, int] = {}

    def dfs(t: int, lengths: list[list[int]], schedule: list[Matching]) -> None:
        # Apply arrivals for slot t
        new_lengths = [row[:] for row in lengths]
        for p in arrivals.get(t, []):
            new_lengths[p.src][p.dst] += 1

        remaining = sum(sum(row) for row in new_lengths)
        future_arrivals = sum(1 for p in TRACE if p.arrival > t)

        if remaining == 0 and future_arrivals == 0:
            # Switch is empty for the first time. The slot in which it became
            # empty is the previous one (since nothing was transmitted at t).
            # We define service_time = last slot with activity.
            st = t - 1 if schedule else -1
            # But more precisely: the schedule already contains t slots
            # (indices 0..t-1). Find the last non-empty matching.
            for k in range(len(schedule) - 1, -1, -1):
                if schedule[k]:
                    st = k
                    break
            if st < best["service_time"]:
                best["service_time"] = st
                best["schedule"] = list(schedule)
            return

        lower_bound = t + ceil((remaining + future_arrivals) / N_PORTS) - 1
        if lower_bound >= best["service_time"]:
            return

        key = (t, tuple(tuple(row) for row in new_lengths))
        if key in memo and memo[key] <= best["service_time"]:
            return
        memo[key] = best["service_time"]

        non_empty = [[new_lengths[i][j] > 0 for j in range(N_PORTS)]
                     for i in range(N_PORTS)]
        matchings = enumerate_matchings(non_empty)

        if remaining == 0:
            dfs(t + 1, new_lengths, schedule + [()])
            return

        # Prefer larger matchings first — heuristic to find tight bounds fast.
        matchings.sort(key=lambda m: -len(m))
        for m in matchings:
            if not m:
                continue  # idle while packets exist is never useful
            next_lengths = [row[:] for row in new_lengths]
            for i, j in m:
                next_lengths[i][j] -= 1
            dfs(t + 1, next_lengths, schedule + [m])

    dfs(0, initial_lengths, [])

    # Replay the best schedule on the actual packet queues to recover
    # per-slot sent packets and backlog.
    voq: list[list[list[Packet]]] = [[[] for _ in range(N_PORTS)] for _ in range(N_PORTS)]
    backlog: list[int] = []
    sent_by_slot: list[list[Packet]] = []

    buf = StringIO()
    buf.write("VOQ — Optimal matching schedule (exhaustive search)\n")
    buf.write("Each slot: matching = {(I_i→O_j)}; packets consumed from VOQ[i][j] head.\n\n")

    for t, m in enumerate(best["schedule"]):
        for p in arrivals.get(t, []):
            voq[p.src][p.dst].append(p)
        sent: list[Packet] = []
        for i, j in m:
            pkt = voq[i][j].pop(0)
            sent.append(pkt)
        sent_by_slot.append(sent)
        remaining = sum(len(voq[i][j]) for i in range(N_PORTS) for j in range(N_PORTS))
        backlog.append(remaining)
        sent_fmt = ", ".join(f"{p.pid}(I{p.src}→O{p.dst})" for p in sent) or "—"
        match_fmt = "{" + ", ".join(f"(I{i}→O{j})" for i, j in m) + "}" if m else "∅"
        buf.write(
            f"t={t:<2d} | match: {match_fmt:32s} | sent: {sent_fmt} | backlog: {remaining}\n"
        )

    buf.write(f"\nTotal Service Time (VOQ-Optimal) = {best['service_time']} slots\n")

    return VOQResult(
        service_time=best["service_time"],
        backlog=backlog,
        schedule=best["schedule"],
        sent_by_slot=sent_by_slot,
        log=buf.getvalue(),
    )


if __name__ == "__main__":
    r = simulate()
    print(r.log)
