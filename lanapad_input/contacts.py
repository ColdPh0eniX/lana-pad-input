"""Contact regions and conservative frame-to-frame associations."""

from math import fsum, hypot, isfinite
from typing import FrozenSet, NamedTuple, Tuple


class Region(NamedTuple):
    x: float
    y: float
    cells: FrozenSet[Tuple[int, int]]


def regions(grid, *, threshold):
    """Extract 8-connected components in row-major seed order.

    Input rows contain baseline-corrected strengths. Weight each selected
    cell by its strength. The centre of the first cell is (0.5, 0.5).
    """
    if not isfinite(threshold) or threshold <= 0:
        raise ValueError("threshold must be positive and finite")
    rows = [tuple(row) for row in grid]
    if not rows or not rows[0] or any(len(row) != len(rows[0]) for row in rows):
        raise ValueError("expected a nonempty rectangular grid")
    remaining = set()
    for y, row in enumerate(rows):
        for x, strength in enumerate(row):
            if not isfinite(strength):
                raise ValueError("expected finite strengths")
            if strength >= threshold:
                remaining.add((x, y))

    result = []
    for seed in sorted(remaining, key=lambda cell: (cell[1], cell[0])):
        if seed not in remaining:
            continue
        remaining.remove(seed)
        stack = [seed]
        cells = set()
        while stack:
            x, y = stack.pop()
            cells.add((x, y))
            for j in range(y - 1, y + 2):
                for i in range(x - 1, x + 2):
                    if (i, j) in remaining:
                        remaining.remove((i, j))
                        stack.append((i, j))

        peak = max(rows[y][x] for x, y in cells)
        total = fsum(rows[y][x] / peak for x, y in cells)
        cx = fsum(x * (rows[y][x] / peak) for x, y in cells) / total
        cy = fsum(y * (rows[y][x] / peak) for x, y in cells) / total
        result.append(Region(cx + 0.5, cy + 0.5, frozenset(cells)))
    return tuple(result)


def match(previous, current, *, radius):
    """Return one previous index or None per current region.

    Both frames must use the same grid. Anchor equal regions first.
    A single-cell signal is returned by regions() but cannot inherit an ID.
    For the other regions, require mutual uniqueness by distance or by
    substantial overlap. Unresolved regions deliberately keep no match.
    """
    if not isfinite(radius) or radius <= 0:
        raise ValueError("radius must be positive and finite")
    old, new = tuple(previous), tuple(current)
    result = [None] * len(new)
    free = {j for j, p in enumerate(old) if len(p.cells) > 1}
    pending = {i for i, p in enumerate(new) if len(p.cells) > 1}

    def assign(pairs, validate):
        owners = {}
        targets = {}
        for i, j in pairs:
            owners.setdefault(i, []).append(j)
            targets.setdefault(j, []).append(i)
        for i, candidates in owners.items():
            j = candidates[0]
            if len(candidates) == len(targets[j]) == 1 and validate(i, j):
                result[i] = j
                pending.remove(i)
                free.remove(j)

    def distance(a, b):
        return hypot(a.x - b.x, a.y - b.y)

    assign(((i, j) for i in pending for j in free if new[i] == old[j]),
           lambda i, j: True)
    # Even a weak secondary intersection can signal a split or a merge.
    # Check all intersections before applying the distance and area limits.
    cross_new = {i: set() for i in pending}
    cross_old = {j: set() for j in free}
    for i in pending:
        for j in free:
            if not new[i].cells.isdisjoint(old[j].cells):
                cross_new[i].add(j)
                cross_old[j].add(i)

    def compatible(i, j):
        return ((not cross_new[i] or cross_new[i] == {j})
                and (not cross_old[j] or cross_old[j] == {i}))

    close = [(i, j) for i in pending for j in free
             if distance(new[i], old[j]) <= radius]
    assign(close, compatible)

    def overlap(a, b):
        return (distance(a, b) <= radius / 2
                and min(len(a.cells), len(b.cells)) >= 3
                and 4 * len(a.cells & b.cells) >= max(len(a.cells), len(b.cells)))

    assign(((i, j) for i, j in close if i in pending and j in free
            and overlap(new[i], old[j])), compatible)
    return tuple(result)
