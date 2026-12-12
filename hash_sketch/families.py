"""Build and query sharded Count-Min feature profiles."""
from .count_min import CountMin


def profiles(shards, layout, candidates):
    combined = CountMin(layout)
    for rows in shards:
        shard = CountMin(layout)
        for key, weight in rows:
            shard.add(key, weight)
        combined = combined.merge(shard)
    return combined.mass, {key: combined.estimate(key) for key in candidates}
