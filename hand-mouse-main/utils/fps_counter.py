"""FPS counter utility."""
import time


class FPSCounter:
    def __init__(self):
        self.prev = time.time()

    def get(self):
        now = time.time()
        fps = 1 / (now - self.prev + 1e-9)
        self.prev = now
        return int(fps)
