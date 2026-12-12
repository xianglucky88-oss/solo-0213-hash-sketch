"""No-false-negative membership of admitted input keys."""
from .bit_array import BitArray
from .probes import probes


class Bloom:
    def __init__(self, layout):
        self.layout = layout
        self.bits = BitArray(layout.width)

    def add(self, key):
        for index in probes(key, self.layout):
            self.bits.mark(index)

    def possibly_contains(self, key):
        return all(self.bits.get(index) for index in probes(key, self.layout))

    def union(self, other):
        if type(other) is not Bloom or self.layout != other.layout:
            raise ValueError('incompatible Bloom filters')
        result = Bloom(self.layout)
        result.bits = self.bits.union(other.bits)
        return result
