from dataclasses import dataclass
from collections import defaultdict


N_PORTS = 3


@dataclass(frozen=True)
class Packet:
    pid: str
    arrival: int
    src: int
    dst: int


TRACE: list[Packet] = [
    Packet("p1",  0, 0, 0),
    Packet("p2",  0, 0, 1),
    Packet("p3",  0, 1, 0),
    Packet("p4",  0, 1, 2),
    Packet("p5",  0, 2, 0),
    Packet("p6",  1, 0, 2),
    Packet("p7",  1, 2, 1),
    Packet("p8",  2, 1, 1),
    Packet("p9",  2, 2, 2),
    Packet("p10", 3, 0, 1),
    Packet("p11", 3, 1, 0),
    Packet("p12", 3, 2, 1),
    Packet("p13", 4, 0, 0),
    Packet("p14", 4, 1, 2),
    Packet("p15", 4, 2, 2),
    Packet("p16", 5, 0, 2),
    Packet("p17", 5, 1, 1),
    Packet("p18", 5, 2, 0),
]


LAST_ARRIVAL: int = max(p.arrival for p in TRACE)


def arrivals_by_slot() -> dict[int, list[Packet]]:
    groups: dict[int, list[Packet]] = defaultdict(list)
    for p in TRACE:
        groups[p.arrival].append(p)
    return dict(groups)
