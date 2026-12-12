import unittest
from collections import Counter

from hash_sketch.ams import MomentSketch
from hash_sketch.bloom import Bloom
from hash_sketch.bottom_k import BottomK
from hash_sketch.config import Layout
from hash_sketch.count_min import CountMin
from hash_sketch.count_sketch import CountSketch
from hash_sketch.hamming import hamming64
from hash_sketch.heavy_hitters import HeavyHitters
from hash_sketch.hll import HyperLogLog
from hash_sketch.jaccard import jaccard
from hash_sketch.join_size import join_size
from hash_sketch.reservoir import EventSample
from hash_sketch.simhash import SimHash


class SketchContracts(unittest.TestCase):
    def test_count_min_remains_an_upper_bound_after_merging(self):
        layout = Layout(7, 3)
        a, b, direct = (CountMin(layout) for _ in range(3))
        truth = Counter()
        for i in range(60):
            key, weight = bytes([i % 31]), i % 7
            (a if i % 2 else b).add(key, weight)
            direct.add(key, weight)
            truth[key] += weight
        merged = a.merge(b)
        self.assertEqual((merged.table, merged.mass), (direct.table, sum(truth.values())))
        for key, count in truth.items():
            self.assertGreaterEqual(merged.estimate(key), count)
        with self.assertRaises(ValueError):
            merged.merge(CountMin(Layout(7, 3, b'other')))

    def test_turnstile_cancellation_and_second_moment(self):
        a, b = (CountSketch(Layout(64, 5)) for _ in range(2))
        a.add(b'token', 7)
        b.add(b'token', -3)
        self.assertEqual(a.merge(b).estimate(b'token'), 4)
        self.assertEqual(join_size(a, b), -21)
        a, b = MomentSketch(), MomentSketch()
        a.add(b'token', 7)
        b.add(b'token', -3)
        self.assertEqual(a.merge(b).estimate(), 16)

    def test_registers_match_independent_of_partition(self):
        left, right, direct = (HyperLogLog(10) for _ in range(3))
        for i in range(5000):
            key = str(i % 2000).encode()
            (right if i % 3 else left).add(key)
            direct.add(key)
        self.assertEqual(left.merge(right).registers, direct.registers)
        self.assertEqual(direct.merge(direct).registers, direct.registers)
        self.assertLess(abs(direct.estimate() - 2000), 200)
        self.assertEqual(HyperLogLog().estimate(), 0)

    def test_weighted_candidate_intervals_across_merge_trees(self):
        shards = [HeavyHitters(2) for _ in range(3)]
        truth = Counter()
        for i in range(100):
            key, weight = bytes([i % 9]), 17 if i % 9 == 0 else i % 3 + 1
            shards[i % 3].add(key, weight)
            truth[key] += weight
        a, b, c = shards
        for merged in (a.merge(b).merge(c), a.merge(b.merge(c)), c.merge(a).merge(b)):
            self.assertLessEqual(len(merged.remainders), 2)
            for key, count in truth.items():
                lo, hi = merged.interval(key)
                self.assertLessEqual(lo, count)
                self.assertLessEqual(count, hi)

    def test_bloom_union_preserves_membership(self):
        a, b = (Bloom(Layout(509, 6)) for _ in range(2))
        keys = [bytes([n]) for n in range(100)]
        for i, key in enumerate(keys):
            (a if i % 2 else b).add(key)
        union = a.union(b)
        self.assertTrue(all(union.possibly_contains(key) for key in keys))

    def test_bottom_k_overlap_and_event_replay(self):
        a, b = BottomK(8), BottomK(8)
        for key in [b'a', b'b', b'c', b'a']:
            a.add(key)
        for key in [b'b', b'c', b'd']:
            b.add(key)
        self.assertEqual(jaccard(a, b), 0.5)
        a, b, direct = (EventSample(5) for _ in range(3))
        for i in reversed(range(100)):
            event = str(i).encode(), str(i % 7)
            (a if i % 3 else b).add(*event)
            direct.add(*event)
        self.assertEqual(b.merge(a).rows, direct.rows)
        self.assertEqual(direct.merge(direct).rows, direct.rows)
        a = EventSample(1)
        a.add(b'id', 'original')
        with self.assertRaises(ValueError):
            a.add(b'id', 'conflict')

    def test_simhash_merge_and_distance(self):
        a, b, direct = (SimHash() for _ in range(3))
        for key, weight in [(b'snow', 2), (b'ice', 5)]:
            (a if weight == 2 else b).add(key, weight)
            direct.add(key, weight)
        self.assertEqual(a.merge(b).distance(direct), 0)
        self.assertEqual(hamming64(0, (1 << 64) - 1), 64)
        with self.assertRaises(ValueError):
            a.distance(SimHash(b'other'))
