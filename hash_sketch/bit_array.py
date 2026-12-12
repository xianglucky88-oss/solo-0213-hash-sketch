"""Compact mutable bits with byte-aligned union."""


class BitArray:
    def __init__(self, size):
        if type(size) is not int or size < 1:
            raise ValueError('positive bit count required')
        self.size = size
        self.data = bytearray((size + 7) // 8)

    def mark(self, index):
        self.data[index >> 3] |= 1 << (index & 7)

    def get(self, index):
        return bool(self.data[index >> 3] & (1 << (index & 7)))

    def union(self, other):
        if self.size != other.size:
            raise ValueError('incompatible bit arrays')
        result = BitArray(self.size)
        result.data[:] = (a | b for a, b in zip(self.data, other.data, strict=True))
        return result
