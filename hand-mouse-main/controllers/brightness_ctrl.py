"""
Brightness Controller using screen-brightness-control.
Works on Windows with most monitors.
"""
import screen_brightness_control as sbc


class BrightnessController:
    def set_brightness(self, percent: int):
        """Set brightness 0–100."""
        percent = max(5, min(100, int(percent)))
        try:
            sbc.set_brightness(percent)
        except Exception:
            pass  # Some monitors don't support software brightness

    def get_brightness(self) -> int:
        """Returns current brightness 0–100."""
        try:
            val = sbc.get_brightness(display=0)
            return val[0] if isinstance(val, list) else int(val)
        except Exception:
            return 50
