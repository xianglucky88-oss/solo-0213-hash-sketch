"""Configure retained event-time buckets and bound their allocation."""
from dataclasses import dataclass

from .config import Layout


@dataclass(frozen=True, slots=True)
class WindowLayout:
    bucket_width: int
    bucket_count: int
    frequency: Layout
    precision: int = 8
    candidates: int = 32

    def __post_init__(self):
        sizes = self.bucket_width, self.bucket_count, self.precision, self.candidates
        if any(type(size) is not int for size in sizes):
            raise ValueError('window sizes must be integers')
        if self.bucket_width < 1 or not 2 <= self.bucket_count <= 256:
            raise ValueError('invalid retention layout')
        if not 4 <= self.precision <= 18 or not 1 <= self.candidates <= 4096:
            raise ValueError('invalid estimator dimensions')
        cells = self.frequency.width * self.frequency.rows + (1 << self.precision) + self.candidates
        if cells * self.bucket_count * 2 > 2_000_000:
            raise ValueError('window storage exceeds the cell budget')

    def bucket(self, timestamp):
        if type(timestamp) is not int:
            raise ValueError('event time must be an integer')
        return timestamp // self.bucket_width

    def boundary(self, timestamp):
        index = self.bucket(timestamp)
        if timestamp != index * self.bucket_width:
            raise ValueError('query boundaries must be aligned with bucket width')
        return index
