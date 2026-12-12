"""Measure distance between fixed-width locality-sensitive fingerprints."""


def hamming64(left, right):
    for value in (left, right):
        if type(value) is not int or not 0 <= value < 1 << 64:
            raise ValueError('expected unsigned 64-bit fingerprints')
    return (left ^ right).bit_count()
