"""Report frequency intervals and the candidates with positive lower bounds."""
from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class FrequencyInterval:
    key: bytes
    lower: int
    upper: int


@dataclass(frozen=True, slots=True)
class WindowReport:
    start: int
    stop: int
    mass: int
    distinct: float
    candidates: tuple[FrequencyInterval, ...]


def summarize(start, stop, bucket, keys):
    keys = set(keys)
    if any(not isinstance(key, bytes) for key in keys):
        raise TypeError('candidate keys must be bytes')
    if bucket is None:
        return WindowReport(start, stop, 0, 0.0,
                            tuple(FrequencyInterval(key, 0, 0) for key in sorted(keys)))
    keys.update(bucket.heavy.remainders)
    estimates = []
    for key in sorted(keys):
        lower, upper = bucket.heavy.interval(key)
        upper = min(upper, bucket.frequencies.estimate(key))
        estimates.append(FrequencyInterval(key, lower, upper))
    return WindowReport(start, stop, bucket.frequencies.mass, bucket.distinct.estimate(), tuple(estimates))
