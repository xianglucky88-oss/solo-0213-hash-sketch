"""Keep a union-compatible sample of unique hashed feature identities."""
from .config import check_seed
from .hashing import hash64
from .minima import least_union, offer


class BottomK:
    def __init__(self, capacity, seed=b''):
        if type(capacity) is not int or capacity < 2:
            raise ValueError('capacity must be at least two')
        check_seed(seed)
        self.capacity, self.seed = capacity, seed
        self.values = []

    def add(self, key):
        offer(self.values, hash64(key, self.seed, b'bottom-k'), self.capacity)

    def merge(self, other):
        if type(other) is not BottomK or (self.capacity, self.seed) != (other.capacity, other.seed):
            raise ValueError('incompatible bottom-k samples')
        result = BottomK(self.capacity, self.seed)
        result.values = least_union(self.values, other.values, self.capacity)
        return result
