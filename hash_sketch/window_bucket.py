"""Keep compatible frequency, distinct-count, and candidate state together."""
from dataclasses import dataclass

from .count_min import CountMin
from .heavy_hitters import HeavyHitters
from .hll import HyperLogLog


@dataclass(slots=True)
class Bucket:
    frequencies: CountMin
    distinct: HyperLogLog
    heavy: HeavyHitters

    @classmethod
    def empty(cls, layout):
        return cls(CountMin(layout.frequency), HyperLogLog(layout.precision, layout.frequency.seed),
                   HeavyHitters(layout.candidates))

    def add(self, key, weight):
        self.frequencies.add(key, weight)
        self.distinct.add(key)
        self.heavy.add(key, weight)

    def combine(self, other):
        return Bucket(self.frequencies.merge(other.frequencies), self.distinct.merge(other.distinct),
                      self.heavy.merge(other.heavy))
