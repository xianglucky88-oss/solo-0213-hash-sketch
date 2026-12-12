"""Matrix of unbounded signed counters with explicit dimension checks."""


def empty_matrix(layout):
    return [[0] * layout.width for _ in range(layout.rows)]


def add_matrices(left, right):
    return [[a + b for a, b in zip(row_a, row_b, strict=True)]
            for row_a, row_b in zip(left, right, strict=True)]


def integral_weight(value, minimum=None):
    if type(value) is not int or (minimum is not None and value < minimum):
        raise ValueError('invalid integer weight')
