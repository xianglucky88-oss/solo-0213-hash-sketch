"""Aggregate independent squared projections by median of equally sized groups."""
from fractions import Fraction
from statistics import median


def median_square(projections, group_size):
    means = (Fraction(sum(x * x for x in projections[i:i + group_size]), group_size)
             for i in range(0, len(projections), group_size))
    return median(means)
