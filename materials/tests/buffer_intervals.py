"""A second Q45 model. Reads and writes have distinct start and finish events.

Only program counters are stored. All token totals, occupied slots and in-progress
operations follow from the ordered local events. Their interleavings are exhaustive
for a fixed number of records.
"""

from collections import deque


def check(n=16, merged=False):
    init = (0, 0, 0)
    goal = (6 * n, 4 * n, 4 * n)
    pending = deque([init])
    seen = {init}
    edges = terminal = 0
    while pending:
        w, a, b = pending.popleft()
        if (w, a, b) == goal:
            terminal += 1
            continue
        step = w % 6
        idx = w // 6
        # writer: P0, P1, begin W, end W, V0, V1
        # reader: P, begin R, end R, V
        issued = [idx + int(step >= 5), idx]
        taken = [(x + 3) // 4 for x in [a, b]]
        free = [2 + a // 4 - (w + 5) // 6, 2 + b // 4 - (w + 4) // 6]
        assert min(free) >= 0
        ready = [issued[i] - taken[i] for i in [0, 1]]
        if merged:
            ready = [sum(ready)] * 2
        assert min(ready) >= 0
        writer_busy = step == 3
        readers_busy = [(j, x // 4) for j, x in enumerate([a, b]) if x % 4 == 2]
        if writer_busy:
            if any(k % 2 == idx % 2 for j, k in readers_busy):
                return (False, "concurrent", w, a, b)
            if idx >= 2 and min((x + 1) // 4 for x in (a, b)) < idx - 1:
                return (False, "early overwrite", w, a, b)
        completed_writes = idx + int(step >= 4)
        for j, k in readers_busy:
            if completed_writes <= k or completed_writes > k + 2:
                return (False, "bad read", w, a, b)
        enabled = [
            w < 6 * n and (step >= 2 or free[step] > 0),
            a < 4 * n and (a % 4 != 0 or ready[0] > 0),
            b < 4 * n and (b % 4 != 0 or ready[1] > 0),
        ]
        if not any(enabled):
            return (False, "deadlock", w, a, b)
        for source, go in enumerate(enabled):
            if not go:
                continue
            after = tuple(current + (j == source) for j, current in enumerate((w, a, b)))
            edges += 1
            if after not in seen:
                seen.add(after)
                pending.append(after)
    return (True, len(seen), edges, terminal)


if __name__ == "__main__":
    print(check())
    print(check(2, True))
