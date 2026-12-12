"""Generate independent Bloom probes with domain separation."""
from .hashing import hash64


def probes(key, layout):
    for row in range(layout.rows):
        yield hash64(key, layout.seed, b'bloom' + bytes([row])) % layout.width
