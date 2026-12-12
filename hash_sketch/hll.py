"""Partitionable distinct-feature estimator."""
from .cardinality import hll_estimate
from .config import check_seed
from .hashing import hash64
from .registers import split_rank


class HyperLogLog:
    def __init__(self, precision=10, seed=b''):
        if type(precision) is not int or not 4 <= precision <= 18:
            raise ValueError('precision must be an integer in [4, 18]')
        check_seed(seed)
        self.precision, self.seed = precision, seed
        self.registers = [0] * (1 << precision)

    def add(self, key):
        index, rank = split_rank(hash64(key, self.seed, b'hll'), self.precision)
        self.registers[index] = max(self.registers[index], rank)

    def estimate(self):
        return hll_estimate(self.registers)

    def merge(self, other):
        if (type(other) is not HyperLogLog or self.precision != other.precision
                or self.seed != other.seed):
            raise ValueError('incompatible HyperLogLog registers')
        result = HyperLogLog(self.precision, self.seed)
        result.registers = list(map(max, self.registers, other.registers))
        return result
