from collections import Counter
from random import Random
import unittest

from hash_sketch.config import Layout
from hash_sketch.window import EventWindow
from hash_sketch.window_layout import WindowLayout


class WindowTests(unittest.TestCase):
    layout = WindowLayout(10, 8, Layout(32, 4), precision=10, candidates=2)

    def test_late_events_invalidate_cached_summary_without_touching_other_intervals(self):
        window = EventWindow(self.layout, 1)
        window.add(-39, b'a', 3)
        window.add(-21, b'b')
        window.add(-11, b'a', 5)
        window.add(1, b'open', 20)
        first = window.query(-40, 0)
        other = window.query(-20, 0)
        self.assertEqual((first.mass, other.mass), (9, 5))
        window.add(-37, b'a', 4)
        self.assertEqual(window.query(-20, 0), other)
        self.assertEqual(window.query(-40, 0).mass, 13)
        window.advance(10)
        self.assertEqual(window.query(0, 10).mass, 20)
        window.advance(300)
        self.assertEqual(window.query(230, 300).mass, 0)
        with self.assertRaises(ValueError):
            window.query(-40, 0)

    def test_weighted_bounds_after_merge_and_all_retained_queries(self):
        rng = Random(310)
        keys = [bytes([i]) for i in range(20)]
        events = [(rng.randrange(-60, 11), rng.choice(keys), rng.randrange(1, 16)) for _ in range(220)]
        shards = [EventWindow(self.layout, 15) for _ in range(3)]
        for i, event in enumerate(events):
            shards[i % 3].add(*event)
        merged = shards[0].merge(shards[1]).merge(shards[2])
        for start in range(-60, 10, 10):
            for stop in range(start + 10, 11, 10):
                exact = Counter()
                for t, key, weight in events:
                    if start <= t < stop:
                        exact[key] += weight
                report = merged.query(start, stop, keys=keys)
                self.assertEqual(report.mass, sum(exact.values()))
                self.assertAlmostEqual(report.distinct, len(exact), delta=2)
                self.assertEqual({item.key for item in report.candidates}, set(keys))
                for item in report.candidates:
                    self.assertLessEqual(item.lower, exact[item.key])
                    self.assertLessEqual(exact[item.key], item.upper)
        before = merged.query(-60, 10)
        shards[0].add(-59, b'new', 111)
        self.assertEqual(merged.query(-60, 10), before)

    def test_reject_invalid_time_ranges_and_merge_pairs(self):
        window = EventWindow(self.layout, 11)
        for t in (-61, 12):
            with self.assertRaises(ValueError):
                window.add(t, b'a')
        for start, stop in ((-2, 0), (0, 20), (0, 0)):
            with self.assertRaises(ValueError):
                window.query(start, stop)
        with self.assertRaises(ValueError):
            window.advance(10)
        with self.assertRaises(ValueError):
            window.merge(EventWindow(self.layout, 12))
        with self.assertRaises(ValueError):
            window.merge(EventWindow(WindowLayout(5, 8, self.layout.frequency), 11))
