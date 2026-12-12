"""Estimate the join cardinality of two token multisets."""
from .median import lower_median
from .row_products import row_products


def join_size(left, right):
    return lower_median(row_products(left, right))
