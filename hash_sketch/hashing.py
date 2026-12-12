"""Portable keyed hashes for exact cross-process sketch compatibility."""
from hashlib import blake2b


def hash64(key, seed, domain):
    if not isinstance(key, bytes):
        raise TypeError('feature keys must be bytes')
    return int.from_bytes(blake2b(key, digest_size=8, key=seed, person=domain).digest(), 'big')


def hash128(key, seed, domain):
    if not isinstance(key, bytes):
        raise TypeError('feature keys must be bytes')
    return int.from_bytes(blake2b(key, digest_size=16, key=seed, person=domain).digest(), 'big')
