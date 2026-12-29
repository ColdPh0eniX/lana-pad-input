"""Reconcile two ordered streams from a single pen in a common clock."""

from math import hypot, isfinite


def _positive(value):
    return isfinite(value) and value > 0


def _ordered(rows):
    previous = None
    for report in rows:
        t, *values = report
        if not all(map(isfinite, (t, *values))):
            raise ValueError("expected finite numbers")
        if previous is not None and t <= previous:
            raise ValueError("each stream needs strictly increasing times")
        previous = t
        yield report


def strokes(positions, pressures, *, ordinary, extended, sample_gap, step):
    """Return a tuple of strokes made of (time, x, y, pressure) tuples.

    positions contains (time, x, y), pressures contains (time, pressure).
    Supply one continuous observation window for one pen. All time limits
    use the input clock, and step uses the coordinates' units. Both streams
    are consumed offline. The points on either pressure boundary are omitted.
    """
    if not all(map(_positive, (ordinary, extended, sample_gap, step))) or extended < ordinary:
        raise ValueError("expected positive limits and extended >= ordinary")

    def connected(a, b):
        return (b[0] - a[0] <= sample_gap
                and hypot(b[1] - a[1], b[2] - a[2]) <= step)

    samples = list(_ordered((t, x, y) for t, x, y in positions))
    previous = None
    active = None
    output = []
    cursor = 0

    for end, level in _ordered((t, value) for t, value in pressures):
        if level < 0:
            raise ValueError("expected nonnegative pressure")
        left, previous = previous, (end, level)
        if left is None:
            continue
        start, prior = left
        span = end - start
        # A zero report always ends contact, even at the same coordinates.
        if not prior or not level or span > extended:
            active = None
            continue
        while cursor < len(samples) and samples[cursor][0] <= start:
            cursor += 1
        first = cursor
        while cursor < len(samples) and samples[cursor][0] < end:
            cursor += 1
        points = samples[first:cursor]

        if span > ordinary:
            # Decide the entire delayed interval before emitting any point.
            # A late report can extend a stroke but never begin one.
            if (not active or len(points) < 2 or not connected(active[-1], points[0])
                    or end - points[-1][0] > sample_gap
                    or any(not connected(a, b) for a, b in zip(points, points[1:]))):
                active = None
                continue

        for point in points:
            if active is None or not connected(active[-1], point):
                active = []
                output.append(active)
            active.append((*point, min(prior, level)))
    return tuple(tuple(stroke) for stroke in output)
