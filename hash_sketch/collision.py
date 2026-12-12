"""Inspect how probed keys share the storage of signed feature summaries."""
from collections import defaultdict
from .row_hash import row_hashes


def collisions(keys, layout):
    buckets = defaultdict(set)
    for key in keys:
        for row, (column, _) in enumerate(row_hashes(key, layout, b'signed')):
            buckets[row, column].add(key)
    return {coordinate: tuple(sorted(keys)) for coordinate, keys in buckets.items() if len(keys) > 1}
