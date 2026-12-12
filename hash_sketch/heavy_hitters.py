"""Mergeable weighted Misra–Gries candidates and deterministic error bounds."""
from .cancel import decrement
from .counters import integral_weight


class HeavyHitters:
    def __init__(self, capacity):
        integral_weight(capacity, 1)
        self.capacity = capacity
        self.remainders = {}
        self.error = 0

    def add(self, key, weight=1):
        if not isinstance(key, bytes):
            raise TypeError('feature keys must be bytes')
        integral_weight(weight, 0)
        if not weight:
            return
        if key not in self.remainders and len(self.remainders) == self.capacity:
            drop = min(weight, min(self.remainders.values()))
            decrement(self.remainders, drop)
            self.error += drop
            weight -= drop
        if weight:
            self.remainders[key] = self.remainders.get(key, 0) + weight

    def interval(self, key):
        low = self.remainders.get(key, 0)
        return low, low + self.error

    def merge(self, other):
        if type(other) is not HeavyHitters or self.capacity != other.capacity:
            raise ValueError('incompatible candidate capacity')
        result = HeavyHitters(self.capacity)
        result.remainders = dict(self.remainders)
        result.error = self.error + other.error
        for key, count in other.remainders.items():
            result.add(key, count)
        return result
