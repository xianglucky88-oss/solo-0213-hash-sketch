"""Keep the least distinct hash values in ascending order."""
from bisect import bisect_left
from heapq import merge
from itertools import groupby, islice


def offer(sorted_values, candidate, limit):
    slot = bisect_left(sorted_values, candidate)
    if slot == limit or (slot < len(sorted_values) and sorted_values[slot] == candidate):
        return
    sorted_values.insert(slot, candidate)
    if len(sorted_values) > limit:
        sorted_values.pop()


def least_union(left, right, limit):
    return list(islice((value for value, _ in groupby(merge(left, right))), limit))
