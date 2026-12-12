"""Retain an order-independent event sample by stable priority."""
from heapq import merge
from itertools import groupby, islice
from .config import check_seed
from .counters import integral_weight
from .priorities import priority


class EventSample:
    def __init__(self, capacity, seed=b''):
        integral_weight(capacity, 1)
        check_seed(seed)
        self.capacity, self.seed = capacity, seed
        self.rows = []

    def add(self, identity, payload):
        self.rows = list(self._unique(merge(self.rows, [(priority(identity, self.seed), payload)],
                                            key=lambda row: row[0])))

    def _unique(self, rows):
        for key, items in islice(groupby(rows, key=lambda row: row[0]), self.capacity):
            _, payload = next(items)
            if any(other != payload for _, other in items):
                raise ValueError('conflicting retained event payloads')
            yield key, payload

    def merge(self, other):
        if type(other) is not EventSample or (self.capacity, self.seed) != (other.capacity, other.seed):
            raise ValueError('incompatible event samples')
        output = EventSample(self.capacity, self.seed)
        output.rows = list(self._unique(merge(self.rows, other.rows, key=lambda row: row[0])))
        return output
