"""Summarize an interval by reusable aligned, power-of-two ranges."""
from collections import OrderedDict


def aligned_ranges(start, stop):
    while start < stop:
        width = 1 << ((stop - start).bit_length() - 1)
        if start:
            width = min(width, start & -start)
        yield start, width
        start += width


class Rollups:
    def __init__(self, capacity):
        self.capacity = capacity
        self.cache = OrderedDict()

    def invalidate(self, index):
        for key in tuple(self.cache):
            start, width = key
            if start <= index < start + width:
                del self.cache[key]

    def expire(self, first):
        for key in tuple(self.cache):
            if key[0] < first:
                del self.cache[key]

    def reduce(self, buckets, start, width):
        if width == 1:
            return buckets.get(start)
        key = start, width
        if key in self.cache:
            self.cache.move_to_end(key)
            return self.cache[key]
        half = width // 2
        a = self.reduce(buckets, start, half)
        b = self.reduce(buckets, start + half, half)
        result = b if a is None else a if b is None else a.combine(b)
        self.cache[key] = result
        if len(self.cache) > self.capacity:
            self.cache.popitem(last=False)
        return result

    def summary(self, buckets, start, stop):
        result = None
        for index, width in aligned_ranges(start, stop):
            item = self.reduce(buckets, index, width)
            if item is not None:
                result = item if result is None else result.combine(item)
        return result
