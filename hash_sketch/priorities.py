"""Stable pseudo-random ordering for distinct event identities."""
from .hashing import hash128


def priority(identity, seed):
    return hash128(identity, seed, b'event-sample'), identity
