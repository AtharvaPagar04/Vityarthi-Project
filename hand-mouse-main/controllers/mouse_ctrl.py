"""
Mouse Controller using PyAutoGUI.
Handles move, left click, right click, and scroll.
"""
import pyautogui
import time

pyautogui.FAILSAFE = False
pyautogui.PAUSE = 0  # Remove built-in delay for performance


class MouseController:
    def __init__(self):
        self._last_click = 0
        self._click_cd = 0.5   # seconds between clicks

    def move(self, x: int, y: int):
        pyautogui.moveTo(x, y)

    def left_click(self):
        if time.time() - self._last_click > self._click_cd:
            pyautogui.click()
            self._last_click = time.time()
            return True
        return False

    def right_click(self):
        if time.time() - self._last_click > self._click_cd:
            pyautogui.rightClick()
            self._last_click = time.time()
            return True
        return False

    def scroll(self, amount: int):
        """amount > 0 = scroll up, < 0 = scroll down."""
        pyautogui.scroll(amount)
