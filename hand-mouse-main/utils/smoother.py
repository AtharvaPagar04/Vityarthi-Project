"""
Smoothing utility to reduce hand tracking jitter.
Uses a moving average over a buffer of recent values.
"""
from collections import deque
import numpy as np


class Smoother:
    """Smooth a single scalar value (e.g. volume level)."""
    def __init__(self, size=5):
        self.buf = deque(maxlen=size)

    def smooth(self, value):
        self.buf.append(value)
        return int(np.mean(self.buf))


class PointSmoother:
    """Smooth (x, y) coordinates (e.g. cursor position)."""
    def __init__(self, size=7):
        self.xbuf = deque(maxlen=size)
        self.ybuf = deque(maxlen=size)

    def smooth(self, x, y):
        self.xbuf.append(x)
        self.ybuf.append(y)
        return int(np.mean(self.xbuf)), int(np.mean(self.ybuf))
