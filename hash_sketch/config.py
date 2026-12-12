"""Hash and matrix layout parameters carried through partition reduction."""
from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class Layout:
    width: int
    rows: int
    seed: bytes = b''

    def __post_init__(self):
        if (type(self.width) is not int or type(self.rows) is not int
                or not 1 <= self.width <= 1 << 24 or not 1 <= self.rows <= 128
                or not isinstance(self.seed, bytes) or len(self.seed) > 64):
            raise ValueError('invalid sketch layout')


def check_seed(seed):
    if not isinstance(seed, bytes) or len(seed) > 64:
        raise ValueError('seed must contain at most 64 bytes')
