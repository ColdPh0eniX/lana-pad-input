import unittest

from lanapad_input import match, regions


def row(*values):
    return regions([values], threshold=1)


class RegionTests(unittest.TestCase):
    def test_diagonal_and_weighted_centre(self):
        a, b = regions([[3, 0, 0, 2], [0, 1, 0, 0]], threshold=1)
        self.assertEqual(a.cells, {(0, 0), (1, 1)})
        self.assertAlmostEqual(a.x, 0.75)
        self.assertAlmostEqual(a.y, 0.75)
        self.assertEqual((b.x, b.y), (3.5, 0.5))

    def test_no_wrap_between_rows(self):
        a, b = regions([[0, 0, 1], [1, 0, 0]], threshold=1)
        self.assertEqual((a.x, b.x), (2.5, 0.5))

    def test_baseline_and_empty_grid(self):
        self.assertEqual(regions([[0, -1, 0.9]], threshold=1), ())
        self.assertEqual(match((), (), radius=2), ())

    def test_large_weights(self):
        self.assertEqual(row(1e308, 1e308)[0].x, 1.0)

    def test_reject_bad_grid_and_limits(self):
        for grid in ([], [[]], [[1], [2, 3]], [[float("inf")]]):
            with self.subTest(grid=grid), self.assertRaises(ValueError):
                regions(grid, threshold=1)
        for limit in (0, -1, float("nan")):
            with self.assertRaises(ValueError):
                regions([[1]], threshold=limit)
            with self.assertRaises(ValueError):
                match((), (), radius=limit)

    def test_ten_contacts_release_without_reassigning(self):
        before = row(*([1, 1, 0] * 10))
        for count in range(10, -1, -1):
            after = row(*([0, 0, 0] * (10 - count) + [1, 1, 0] * count))
            self.assertEqual(match(before, after, radius=2), tuple(range(10 - count, 10)))

    def test_stationary_anchor_and_nearby_moving_contact(self):
        before = row(1, 1, 0, 1, 1, 0)
        after = row(1, 1, 0, 0, 1, 1)
        self.assertEqual(match(before, after, radius=5), (0, 1))
        self.assertEqual(match(before[::-1], after, radius=5), (1, 0))

    def test_overlap_breaks_tie(self):
        before = row(1, 1, 1, 0, 1, 1, 1, 0)
        after = row(0, 1, 1, 1, 0, 1, 1, 1)
        self.assertEqual(match(before, after, radius=6), (0, 1))

    def test_no_duplicate_id_on_split_or_merge(self):
        wide = row(1, 1, 1, 1, 1, 1, 1)
        two = row(1, 1, 1, 0, 1, 1, 1)
        self.assertEqual(match(wide, two, radius=5), (None, None))
        self.assertEqual(match(two, wide, radius=5), (None,))

    def test_small_neighbour_prevents_false_match_on_partial_merge(self):
        before = row(1, 1, 1, 0, 1, 1, 0, 0)
        after = row(0, 0, 1, 1, 1, 0, 0, 0)
        for radius in (2, 5):
            self.assertEqual(match(before, after, radius=radius), (None,))
            self.assertEqual(match(after, before, radius=radius), (None, None))

    def test_ambiguous_neighbours_are_unassigned(self):
        before = row(1, 1, 0, 0, 1, 1)
        after = row(0, 0, 1, 1, 0, 0)
        self.assertEqual(match(before, after, radius=2), (None,))

    def test_new_single_cell_without_history(self):
        before = row(1, 0, 0, 0)
        self.assertEqual(match(before, before, radius=3), (None,))
        self.assertEqual(match(before, row(1, 1, 0, 0), radius=3), (None,))

    def test_distance_limit(self):
        before = row(1, 1, 0, 0)
        after = row(0, 0, 1, 1)
        self.assertEqual(match(before, after, radius=1), (None,))
        self.assertEqual(match(before, after, radius=2), (0,))

    def test_all_pairs_of_eight_cell_rows(self):
        frames = [row(*(mask >> i & 1 for i in range(8))) for mask in range(256)]
        for old in frames:
            for new in frames:
                forward = match(old, new, radius=3)
                reverse = match(new, old, radius=3)
                self.assertEqual(len(forward), len(new))
                for i, j in enumerate(forward):
                    if j is not None:
                        # An exact inverse rules out double use of one identity.
                        self.assertEqual(reverse[j], i)
                        owners = [p for p in old if len(p.cells) > 1
                                  and not p.cells.isdisjoint(new[i].cells)]
                        self.assertLessEqual(len(owners), 1)
