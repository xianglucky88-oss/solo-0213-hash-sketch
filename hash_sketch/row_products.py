"""Independent row dot products for compatible signed sketches."""
from .count_sketch import CountSketch


def row_products(a, b):
    if not isinstance(a, CountSketch) or not isinstance(b, CountSketch) or a.layout != b.layout:
        raise ValueError('incompatible Count-Sketches')
    for x, y in zip(a.table, b.table, strict=True):
        yield sum(p * q for p, q in zip(x, y, strict=True))
