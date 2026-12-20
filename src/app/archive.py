"""Середній розмір списку за поточне локальне вікно звернень."""

from time import monotonic

WINDOW_SECONDS = 90
SAMPLE_EVERY = 3


class RecentWindow:
    def __init__(self, clock=monotonic) -> None:
        self._clock = clock
        self._started = self._clock()
        self._total = 0
        self._size = 0

    def observe(self, count: int) -> float | None:
        now = self._clock()
        if now - self._started >= WINDOW_SECONDS:
            self._started = now
            self._total = 0
            self._size = 0

        self._total += count
        self._size += 1
        if self._size % SAMPLE_EVERY:
            return None
        return round(self._total / self._size, 2)


window = RecentWindow()
