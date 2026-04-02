"""
Gesture Classifier.
Converts MediaPipe hand landmarks into named gestures.

After flipping the frame:
  MediaPipe "Left"  label  →  user's RIGHT hand  →  MOUSE control
  MediaPipe "Right" label  →  user's LEFT  hand  →  SYSTEM control
"""
import math


# Landmark index constants
WRIST = 0
THUMB_CMC, THUMB_MCP, THUMB_IP, THUMB_TIP = 1, 2, 3, 4
INDEX_MCP, INDEX_PIP, INDEX_DIP, INDEX_TIP = 5, 6, 7, 8
MIDDLE_MCP, MIDDLE_PIP, MIDDLE_DIP, MIDDLE_TIP = 9, 10, 11, 12
RING_MCP, RING_PIP, RING_DIP, RING_TIP = 13, 14, 15, 16
PINKY_MCP, PINKY_PIP, PINKY_DIP, PINKY_TIP = 17, 18, 19, 20


def dist(lms, a, b):
    """Pixel distance between two landmark indices."""
    x1, y1 = lms[a]
    x2, y2 = lms[b]
    return math.hypot(x2 - x1, y2 - y1)


def fingers_up(lms_norm, hand_type):
    """
    Returns [thumb, index, middle, ring, pinky] → 1 = up, 0 = down.
    hand_type is MediaPipe label: 'Left' or 'Right' (after frame flip).
    """
    f = []
    # Thumb: compare x axis (direction flips after mirror)
    if hand_type == "Right":   # user's left hand
        f.append(1 if lms_norm[THUMB_TIP][0] < lms_norm[THUMB_IP][0] else 0)
    else:                       # user's right hand (appears as "Left" after flip)
        f.append(1 if lms_norm[THUMB_TIP][0] > lms_norm[THUMB_IP][0] else 0)
    # Other 4 fingers: tip y < pip y means finger is raised
    for tip in [INDEX_TIP, MIDDLE_TIP, RING_TIP, PINKY_TIP]:
        f.append(1 if lms_norm[tip][1] < lms_norm[tip - 2][1] else 0)
    return f   # [thumb, index, middle, ring, pinky]


class GestureClassifier:
    """
    Classifies gestures for mouse (right hand) and system (left hand).
    Returns (gesture_name, fingers_list, extra_data)
    """

    PINCH_THRESH = 45   # pixels – how close tip must be to thumb to count as a tap/click

    # ── RIGHT HAND (mouse) ────────────────────────────────────────────────
    def classify_mouse(self, lms, lms_norm, hand_type="Left"):
        f = fingers_up(lms_norm, hand_type)

        d_idx_thumb = dist(lms, INDEX_TIP, THUMB_TIP)   # index pinch = left click
        d_mid_thumb = dist(lms, MIDDLE_TIP, THUMB_TIP)  # middle pinch = right click

        # ── TWO-FINGER SCROLL (index + middle both up, ring/pinky down)
        # Just like two-finger scroll on a laptop trackpad
        if f[1] == 1 and f[2] == 1 and f[3] == 0 and f[4] == 0:
            return "SCROLL", f, lms[INDEX_TIP]

        # ── LEFT CLICK: tap index finger to thumb tip (pinch)
        if d_idx_thumb < self.PINCH_THRESH:
            return "LEFT_CLICK", f, lms[INDEX_TIP]

        # ── RIGHT CLICK: tap middle finger to thumb tip (pinch)
        if d_mid_thumb < self.PINCH_THRESH:
            return "RIGHT_CLICK", f, lms[MIDDLE_TIP]

        # ── MOVE: index finger extended (single finger = cursor moves)
        if f[1] == 1:
            return "MOVE", f, lms[INDEX_TIP]

        return "NEUTRAL", f, None


    # ── LEFT HAND (system) ────────────────────────────────────────────────
    def classify_system(self, lms, lms_norm, hand_type="Right"):
        f = fingers_up(lms_norm, hand_type)
        d_idx_mid      = dist(lms, INDEX_TIP, MIDDLE_TIP)
        d_thumb_pinky  = dist(lms, THUMB_TIP, PINKY_TIP)   # full hand spread

        # FIST → mute
        if f == [0, 0, 0, 0, 0]:
            return "MUTE", f, None

        # OPEN PALM (all 5 fingers up) → VOLUME
        # Stretch fingers wide = louder | bring together = quieter
        # We use thumb-tip to pinky-tip distance as the level
        if f == [1, 1, 1, 1, 1]:
            return "VOLUME", f, d_thumb_pinky

        # INDEX ONLY → Play / Pause  (replaces old lock screen slot)
        if f == [0, 1, 0, 0, 0]:
            return "PLAY_PAUSE", f, None

        # ROCK 🤘 (thumb + pinky) → task manager
        if f == [1, 0, 0, 0, 1]:
            return "TASK_MANAGER", f, None

        # ✌️ + pinky → screenshot
        if f == [0, 1, 1, 0, 1]:
            return "SCREENSHOT", f, None

        # 3 fingers (index+middle+ring) → previous track
        if f == [0, 1, 1, 1, 0]:
            return "PREV_TRACK", f, None

        # middle+ring+pinky → next track
        if f == [0, 0, 1, 1, 1]:
            return "NEXT_TRACK", f, None

        # Index + middle only → brightness control
        if f[0] == 0 and f[1] == 1 and f[2] == 1 and f[3] == 0 and f[4] == 0:
            return "BRIGHTNESS", f, d_idx_mid

        return "NEUTRAL", f, None
