"""Split a hash into a register index and a leading-zero rank."""


def split_rank(value, precision):
    rest = 64 - precision
    return value >> rest, rest - (value & ((1 << rest) - 1)).bit_length() + 1
