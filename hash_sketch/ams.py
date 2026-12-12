"""Estimate the feature frequency second moment without key retention."""
from .ams_estimate import median_square
from .config import check_seed
from .counters import integral_weight
from .sign_rows import signs


class MomentSketch:
    def __init__(self, groups=5, group_size=16, seed=b''):
        integral_weight(groups, 1)
        integral_weight(group_size, 1)
        check_seed(seed)
        if groups * group_size > 8192:
            raise ValueError('too many projections')
        self.groups, self.group_size, self.seed = groups, group_size, seed
        self.projections = [0] * (groups * group_size)

    def add(self, key, delta=1):
        integral_weight(delta)
        for i, sign in enumerate(signs(key, self.seed, len(self.projections))):
            self.projections[i] += sign * delta

    def estimate(self):
        return median_square(self.projections, self.group_size)

    def merge(self, other):
        config = (self.groups, self.group_size, self.seed)
        if type(other) is not MomentSketch or config != (other.groups, other.group_size, other.seed):
            raise ValueError('incompatible moment projections')
        result = MomentSketch(*config)
        result.projections = [a + b for a, b in zip(self.projections, other.projections, strict=True)]
        return result
