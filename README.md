<h1 align="center">Lana Pad Input</h1>

<p align="center">
  <strong>Python 3.9+</strong> &nbsp; · &nbsp; Standard library &nbsp; · &nbsp; Offline &nbsp; · &nbsp; Synthetic data
</p>

<p align="center">
  <strong><a href="#run-the-tests">Run the tests</a></strong> &nbsp; · &nbsp;
  <a href="#share-a-test-case">Share a test case</a> &nbsp; · &nbsp;
  <a href="PROVENANCE.md">Provenance and scope</a>
</p>

Small Python experiments for two questions that came up while developing pen and multitouch support for the Huawei MateBook E 2023.

| Experiment | Question |
| --- | --- |
| [**Pen strokes**](#try-a-delayed-reading) | Can a delayed pressure reading continue a stroke without drawing a bridge over a real pen lift? |
| [**Multitouch**](#match-contact-regions) | Which contact regions can keep their identity when several fingers move or lift at once? |

The functions take numbers in memory. All examples use synthetic data. They run offline on a computer with Python 3.9 or later and the standard library.

> **The repository contains no installable tablet driver.**

## Run the tests

From the repository root, run

```sh
python3 -BS -m unittest discover -s tests
```

The tests include **all 65,536 ordered pairs** of binary rows eight cells wide. They check that each match is reversible and that no two regions inherit the same contact. This small exhaustive test covers one-dimensional patterns. Other cases exercise diagonal adjacency, weighted centres, ambiguous merges and missing measurements.

## Try a delayed reading

Run the following examples from the same directory. The numbers are illustrative. Times use one clock, with no particular time unit required.

```python
from lanapad_input import strokes

points = [(t, t / 4, 1) for t in range(13)]
limits = dict(ordinary=4, extended=8, sample_gap=2, step=1)
late = [(0, 3), (4, 4), (12, 2)]
ink = strokes(points, late, **limits)
assert [len(s) for s in ink] == [10]

lift = [(0, 3), (4, 4), (6, 0), (8, 3), (12, 2)]
ink = strokes(points, lift, **limits)
assert [len(s) for s in ink] == [3, 3]
```

Pass positions as `(time, x, y)` and pressures as `(time, level)`. Each stream must have strictly increasing times. Use one pen per call and start a new call after any known loss of data. The result groups `(time, x, y, level)` samples into strokes.

Two positive pressure readings support points strictly between them. The result uses the lower level.

* A gap up to `ordinary` may start a stroke.
* A longer gap up to `extended` can only continue an existing stroke with at least two interior measurements.
* Consecutive samples must stay within both `sample_gap` in time and `step` in distance. The last sample also has to be recent enough when the delayed reading arrives.

**A zero pressure reading breaks the stroke.** If the pen lifts and returns between readings, neither stream may contain evidence of that lift. This method cannot recover an unobserved event.

## Match contact regions

```python
from lanapad_input import match, regions

before = regions([[3, 3, 0, 2, 2, 0]], threshold=1)
after = regions([[0, 0, 0, 0, 2, 2]], threshold=1)
assert match(before, after, radius=2) == (1,)
```

The result says that the remaining region matches index 1 in the previous frame. Indices start at zero. Each unmatched region gets `None`. Persistent IDs across a session are the caller's responsibility.

Use rectangular grids with the same geometry and a common baseline already removed. Cells at or above the positive threshold connect through edges or corners. Their strengths weight the centre, with the first cell centred at `(0.5, 0.5)`. The radius is in grid cells.

Exact matches are anchored first. The matcher then tries mutually unique neighbours, followed by strong overlap within half the radius. **A single cell cannot inherit an identity.** Ambiguous regions may lose their identity, especially when two contacts merge or cross.

## Share a test case

Please include the smallest synthetic inputs that reproduce the problem, the thresholds, the Python version, the expected result and the result you got. A short assertion is ideal.

> Keep handwriting, device identifiers, system logs, firmware and personal data out of reports.

See [Provenance and scope](PROVENANCE.md) for the differences from the experimental tablet build.
