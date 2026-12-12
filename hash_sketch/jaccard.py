"""Sample the overlap among the union's lowest ranks."""
from .bottom_k import BottomK


def jaccard(left, right):
    if not isinstance(left, BottomK) or not isinstance(right, BottomK):
        raise TypeError('expected bottom-k samples')
    sample = left.merge(right).values
    overlap = set(left.values).intersection(right.values)
    return sum(value in overlap for value in sample) / len(sample) if sample else 1.0
