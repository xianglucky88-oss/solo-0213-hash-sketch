"""Repeat independent Rademacher projections of each key."""
from .hashing import hash128


def signs(key, seed, rows):
    for block in range((rows + 127) // 128):
        word = hash128(key, seed, b'ams' + block.to_bytes(2, 'big'))
        for bit in range(min(128, rows - 128 * block)):
            yield 1 if word & (1 << bit) else -1
