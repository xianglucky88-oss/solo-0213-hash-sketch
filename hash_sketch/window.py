"""Merge fixed-memory sketches over watermark-aligned event-time ranges."""
from .counters import integral_weight
from .window_bucket import Bucket
from .window_report import summarize
from .window_rollup import Rollups


class EventWindow:
    def __init__(self, layout, watermark):
        layout.bucket(watermark)
        self.layout = layout
        self._watermark = watermark
        self._buckets = {}
        self._rollups = Rollups(layout.bucket_count)

    @property
    def watermark(self):
        return self._watermark

    def _retention(self):
        current = self.layout.bucket(self._watermark)
        return current - self.layout.bucket_count + 1, current

    def advance(self, watermark):
        self.layout.bucket(watermark)
        if watermark < self._watermark:
            raise ValueError('watermark cannot go backwards')
        self._watermark = watermark
        first, _ = self._retention()
        self._buckets = {index: bucket for index, bucket in self._buckets.items() if index >= first}
        self._rollups.expire(first)

    def add(self, timestamp, key, weight=1):
        index = self.layout.bucket(timestamp)
        if not isinstance(key, bytes):
            raise TypeError('event keys must be bytes')
        integral_weight(weight, 1)
        first, _ = self._retention()
        if index < first or timestamp > self._watermark:
            raise ValueError('event time lies outside retention or after the watermark')
        if index not in self._buckets:
            self._buckets[index] = Bucket.empty(self.layout)
        self._buckets[index].add(key, weight)
        self._rollups.invalidate(index)

    def query(self, start, stop, *, keys=()):
        first, last = self._retention()
        a, b = self.layout.boundary(start), self.layout.boundary(stop)
        if not first <= a < b <= last:
            raise ValueError('expected nonempty completed buckets within retention')
        return summarize(start, stop, self._rollups.summary(self._buckets, a, b), keys)

    def merge(self, other):
        if (not isinstance(other, EventWindow) or self.layout != other.layout
                or self.watermark != other.watermark):
            raise ValueError('windows must share layout and watermark')
        result = EventWindow(self.layout, self.watermark)
        for index in self._buckets.keys() | other._buckets.keys():
            a, b = self._buckets.get(index), other._buckets.get(index)
            result._buckets[index] = (a or Bucket.empty(self.layout)).combine(b or Bucket.empty(self.layout))
        return result
