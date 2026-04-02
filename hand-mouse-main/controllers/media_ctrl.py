"""
Media Controller using keyboard library.
Controls play/pause, next track, previous track.
"""
import keyboard
import time


class MediaController:
    def __init__(self):
        self._last = 0
        self._cd = 1.5  # seconds between media actions

    def _act(self, key: str, label: str):
        if time.time() - self._last > self._cd:
            keyboard.send(key)
            self._last = time.time()
            return True
        return False

    def play_pause(self):
        return self._act("play/pause media", "Play/Pause")

    def next_track(self):
        return self._act("next track", "Next Track")

    def prev_track(self):
        return self._act("previous track", "Prev Track")
