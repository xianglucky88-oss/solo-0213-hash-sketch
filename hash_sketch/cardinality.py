"""HyperLogLog estimate with its small-range zero-register correction."""
from math import fsum, log


def hll_estimate(registers):
    count = len(registers)
    alpha = {16: 0.673, 32: 0.697, 64: 0.709}.get(count, 0.7213 / (1 + 1.079 / count))
    raw = alpha * count * count / fsum(2.0 ** -rank for rank in registers)
    empty = registers.count(0)
    return count * log(count / empty) if empty and raw <= 2.5 * count else raw
