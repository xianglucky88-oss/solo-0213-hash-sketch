"""One-sided frequency estimates for insertion-only feature streams."""
from .counters import add_matrices, empty_matrix, integral_weight
from .row_hash import row_hashes


class CountMin:
    def __init__(self, layout):
        self.layout = layout
        self.table = empty_matrix(layout)
        self.mass = 0

    def add(self, key, weight=1):
        integral_weight(weight, 0)
        for row, (column, _) in zip(self.table, row_hashes(key, self.layout, b'min')):
            row[column] += weight
        self.mass += weight

    def estimate(self, key):
        return min(row[column] for row, (column, _) in zip(
            self.table, row_hashes(key, self.layout, b'min')))

    def merge(self, other):
        if type(other) is not CountMin or self.layout != other.layout:
            raise ValueError('incompatible Count-Min layout')
        result = CountMin(self.layout)
        result.table = add_matrices(self.table, other.table)
        result.mass = self.mass + other.mass
        return result
