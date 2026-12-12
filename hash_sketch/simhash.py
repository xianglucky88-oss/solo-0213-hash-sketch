"""Produce partition-invariant locality-sensitive signatures."""
from .config import check_seed
from .counters import integral_weight
from .hashing import hash64
from .hamming import hamming64
from .sim_bits import signature, update_votes


class SimHash:
    def __init__(self, seed=b''):
        check_seed(seed)
        self.seed = seed
        self.votes = [0] * 64

    def add(self, key, weight=1):
        integral_weight(weight, 0)
        update_votes(self.votes, hash64(key, self.seed, b'simhash'), weight)

    def fingerprint(self):
        return signature(self.votes)

    def distance(self, other):
        if type(other) is not SimHash or self.seed != other.seed:
            raise ValueError('incompatible SimHash seeds')
        return hamming64(self.fingerprint(), other.fingerprint())

    def merge(self, other):
        if type(other) is not SimHash or self.seed != other.seed:
            raise ValueError('incompatible SimHash seeds')
        merged = SimHash(self.seed)
        merged.votes = [a + b for a, b in zip(self.votes, other.votes, strict=True)]
        return merged
