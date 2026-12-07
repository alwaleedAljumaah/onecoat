"""OneCoat zipper system as a finite state machine with guards.

This is a discrete-event system operated open-loop by the wearer. It is not a
feedback control system: nothing is measured and nothing is regulated. The
guards act like a supervisor (Ramadge-Wonham style) that disables actions in
states where they must not happen.

State x = (z1, belt, z2, z3, z4), each 0 or 1:
    z1    main two-way zipper   1 closed    0 open
    belt                        1 on        0 off
    z2    waist zipper          1 joined    0 detached (jacket + skirt blanket)
    z3    rear hem zipper       1 stowed    0 extension deployed
    z4    hood                  1 attached  0 detached

Ported from zipper_model.js on the OneCoat evidence page.
Run:  python model/zipper_model.py
"""

from __future__ import annotations

from collections import deque
from itertools import product

VARS = ("z1", "belt", "z2", "z3", "z4")
COAT = (1, 1, 1, 1, 1)   # start state: belted, closed, full length, hood on


def blocked_reason(s: tuple, var: str) -> str:
    """Return why toggling `var` is not allowed in state s, or '' if allowed."""
    z1, belt, z2, z3, _ = s
    if var == "z2":
        if belt == 1:
            return "The belt covers the waist zipper."
        if z1 == 1:
            return "Open the front to reach the waist zipper."
        if z3 == 0:
            return "Stow the extension first; it would drag."
    if var == "z3" and z2 != 1:
        return "The skirt is detached, so there is no extension to release."
    return ""


def toggle(s: tuple, var: str) -> tuple:
    i = VARS.index(var)
    return s[:i] + (1 - s[i],) + s[i + 1:]


def neighbours(s: tuple):
    for v in VARS:
        if not blocked_reason(s, v):
            yield v, toggle(s, v)


def mode(s: tuple) -> str:
    z1, _, z2, z3, _ = s
    if z2 == 0:
        return "Jacket plus skirt blanket"
    if z3 == 0:
        return "Bag" if z1 == 1 else "Open blanket (not a rated state)"
    return "Coat" if z1 == 1 else "Open coat (ventilating)"


# Named targets: belt and hood are free.
TARGETS = {
    "Coat": lambda s: s[2] == 1 and s[3] == 1 and s[0] == 1,
    "Jacket": lambda s: s[2] == 0 and s[0] == 1,
    "Bag": lambda s: s[2] == 1 and s[3] == 0 and s[0] == 1,
}
STARTS = {"Coat": COAT, "Jacket": (1, 1, 0, 1, 1), "Bag": (1, 1, 1, 0, 1)}


def reachable(start: tuple = COAT) -> set:
    seen, q = {start}, deque([start])
    while q:
        s = q.popleft()
        for _, n in neighbours(s):
            if n not in seen:
                seen.add(n)
                q.append(n)
    return seen


def shortest_path(start: tuple, goal) -> list:
    """BFS; returns the list of toggled variables, or None."""
    prev = {start: None}
    q = deque([start])
    while q:
        s = q.popleft()
        if goal(s):
            path = []
            while prev[s] is not None:
                s, v = prev[s]
                path.append(v)
            return path[::-1]
        for v, n in neighbours(s):
            if n not in prev:
                prev[n] = (s, v)
                q.append(n)
    return None


def all_pairs_distance(states: set) -> dict:
    dist = {}
    for a in states:
        d, q = {a: 0}, deque([a])
        while q:
            s = q.popleft()
            for _, n in neighbours(s):
                if n not in d:
                    d[n] = d[s] + 1
                    q.append(n)
        dist[a] = d
    return dist


def summary() -> dict:
    R = reachable()
    transitions = sum(1 for s in R for _ in neighbours(s))
    blocked = sum(1 for s in R for v in VARS if blocked_reason(s, v))
    dist = all_pairs_distance(R)
    strongly_connected = all(len(dist[a]) == len(R) for a in R)
    diameter = max(max(d.values()) for d in dist.values())
    unreachable = [s for s in product((0, 1), repeat=5) if s not in R]
    per_mode = {}
    for s in R:
        per_mode[mode(s)] = per_mode.get(mode(s), 0) + 1
    table = {a: {b: len(shortest_path(STARTS[a], TARGETS[b])) for b in TARGETS}
             for a in STARTS}
    return {"reachable": len(R), "transitions": transitions, "blocked_pairs": blocked,
            "pairs_checked": len(R) * len(VARS), "strongly_connected": strongly_connected,
            "diameter": diameter, "unreachable": unreachable, "per_mode": per_mode,
            "distance_table": table}


if __name__ == "__main__":
    r = summary()
    print(f"Reachable states: {r['reachable']} of 32")
    print(f"Unreachable: all have z2 detached and z3 deployed -> "
          f"{all(s[2] == 0 and s[3] == 0 for s in r['unreachable'])}")
    print(f"Directed transitions: {r['transitions']}")
    print(f"Strongly connected (no dead ends): {r['strongly_connected']}")
    print(f"Longest shortest path: {r['diameter']} actions")
    print(f"Blocked (state, toggle) pairs: {r['blocked_pairs']} of {r['pairs_checked']}")
    print("States per mode:", r["per_mode"])
    print("\nFewest actions (from \\ to):")
    print(f"{'':8}" + "".join(f"{b:>8}" for b in TARGETS))
    for a, row in r["distance_table"].items():
        print(f"{a:8}" + "".join(f"{row[b]:>8}" for b in TARGETS))
    for a, b in (("Coat", "Jacket"), ("Jacket", "Bag"), ("Coat", "Bag")):
        print(f"{a} -> {b}: {' , '.join(shortest_path(STARTS[a], TARGETS[b]))}")
