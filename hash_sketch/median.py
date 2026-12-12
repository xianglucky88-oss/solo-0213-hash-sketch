"""Lower median of integer row estimates without float conversion."""


def lower_median(values):
    ordered = sorted(values)
    if not ordered:
        raise ValueError('expected a median input')
    return ordered[(len(ordered) - 1) // 2]
