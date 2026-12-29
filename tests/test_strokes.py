import unittest

from lanapad_input import strokes


def line(times):
    return [(t, t / 4, 1) for t in times]


def split(positions, pressures):
    return strokes(positions, pressures, ordinary=4, extended=8, sample_gap=2, step=1)


class StrokeTests(unittest.TestCase):
    def test_strict_bracketing_and_smaller_level(self):
        points = line(range(9))
        result = split(points, [(1, 4), (4, 2), (7, 5)])
        self.assertEqual(result, (tuple((*points[t], 2) for t in (2, 3, 5, 6)),))

    def test_delayed_report_continues_dense_motion(self):
        result = split(line(range(13)), [(0, 3), (4, 4), (12, 2)])
        self.assertEqual(len(result), 1)
        self.assertEqual([p[0] for p in result[0]], [1, 2, 3, 5, 6, 7, 8, 9, 10, 11])

    def test_delayed_pair_cannot_start_a_stroke(self):
        self.assertEqual(split(line(range(9)), [(0, 3), (8, 3)]), ())

    def test_expired_pair_splits_even_smooth_motion(self):
        result = split(line(range(18)), [(0, 2), (4, 3), (13, 3), (17, 3)])
        self.assertEqual([[p[0] for p in s] for s in result], [[1, 2, 3], [14, 15, 16]])

    def test_bad_delay_rejects_the_whole_interval(self):
        for points in (line([3, 5]), line([3, 5, 6]), line([3, 5, 10]),
                       line([3, 7, 9, 11]), line([3, 5, 7]) + [(9, 20, 1), (11, 3, 1)]):
            with self.subTest(points=points):
                self.assertEqual(split(points, [(0, 4), (4, 4), (12, 4)]),
                                 (((3, 0.75, 1, 4),),))

    def test_zero_splits_even_at_same_location(self):
        pts = [(0.5, 1, 1), (2.5, 1, 1)]
        reports = [(0, 1), (1, 1), (1.5, 0), (2, 1), (3, 1)]
        self.assertEqual(split(pts, reports), (((0.5, 1, 1, 1),), ((2.5, 1, 1, 1),)))

    def test_ordinary_pair_splits_on_teleport_or_missing_positions(self):
        pts = [(0.5, 0, 0), (1, 2, 0), (3.5, 2, 0)]
        result = split(pts, [(0, 9), (4, 10)])
        self.assertEqual([len(s) for s in result], [1, 1, 1])

    def test_no_extrapolation_from_a_single_report(self):
        self.assertEqual(split(line([1, 2]), [(0, 5)]), ())
        self.assertEqual(split([], [(0, 1), (1, 1)]), ())

    def test_unordered_or_invalid_inputs(self):
        for pts, readings in ((line([1, 1]), []), (line([2, 1]), []),
                              ([(1, float("nan"), 2)], []), ([], [(1, -1)]),
                              ([], [(0, 1), (0, 3)]), ([], [(2, 1), (1, 2)])):
            with self.subTest(pts=pts, readings=readings), self.assertRaises(ValueError):
                split(pts, readings)

    def test_invalid_window(self):
        with self.assertRaises(ValueError):
            strokes([], [], ordinary=4, extended=3, sample_gap=2, step=1)

    def test_distinct_strokes_in_one_trace(self):
        # Four lifts separate five nearby strokes. All positions are collinear.
        reports = [(t, 0 if t % 6 == 0 else 1) for t in range(31)]
        result = split(((t + 0.5, t / 10, 0) for t in range(30)), iter(reports))
        self.assertEqual([len(s) for s in result], [4] * 5)
