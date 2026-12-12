"""Independent row addressing and sign selection."""
from .hashing import hash128


def row_hashes(key, layout, family):
    for row in range(layout.rows):
        value = hash128(key, layout.seed, family + row.to_bytes(1, 'big'))
        yield (value >> 1) % layout.width, 1 if value & 1 else -1
