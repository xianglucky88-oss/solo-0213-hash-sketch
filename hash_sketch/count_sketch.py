"""Signed frequency estimates under insertions and deletions."""
from .counters import add_matrices, empty_matrix, integral_weight
from .median import lower_median
from .row_hash import row_hashes


class CountSketch:
    def __init__(self, layout):
        self.layout = layout
        self.table = empty_matrix(layout)

    def add(self, key, delta=1):
        integral_weight(delta)
        for row, (column, sign) in zip(self.table, row_hashes(key, self.layout, b'signed')):
            row[column] += sign * delta

    def estimate(self, key):
        return lower_median(row[column] * sign for row, (column, sign) in zip(
            self.table, row_hashes(key, self.layout, b'signed')))

    def merge(self, other):
        if type(other) is not CountSketch or self.layout != other.layout:
            raise ValueError('incompatible Count-Sketch layout')
        result = CountSketch(self.layout)
        result.table = add_matrices(self.table, other.table)
        return result
