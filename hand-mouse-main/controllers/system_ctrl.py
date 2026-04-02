"""
System Controller – screenshot, lock screen, task manager.
"""
import ctypes
import subprocess
import pyautogui
import time
import os
from datetime import datetime


class SystemController:
    def __init__(self):
        self._last = 0
        self._cd = 2.0  # cooldown between system actions (seconds)

    def _can_act(self):
        if time.time() - self._last > self._cd:
            self._last = time.time()
            return True
        return False

    def screenshot(self):
        """Capture screenshot and save to Desktop."""
        if self._can_act():
            ts = datetime.now().strftime("%Y%m%d_%H%M%S")
            path = os.path.join(os.path.expanduser("~"), "Desktop", f"gesture_shot_{ts}.png")
            img = pyautogui.screenshot()
            img.save(path)
            return path
        return None

    def lock_screen(self):
        """Lock the Windows workstation."""
        if self._can_act():
            ctypes.windll.user32.LockWorkStation()
            return True
        return False

    def open_task_manager(self):
        """Open Task Manager."""
        if self._can_act():
            subprocess.Popen(["taskmgr"])
            return True
        return False
