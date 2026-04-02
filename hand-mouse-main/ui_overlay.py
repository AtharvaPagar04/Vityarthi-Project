"""
UI Overlay – draws the HUD on the webcam frame.
Shows: FPS, active gesture, volume bar, brightness bar, action message.
"""
import cv2
import numpy as np

# Colour palette
COL_ACCENT   = (0, 220, 180)     # teal-green
COL_VOL      = (0, 200, 255)     # orange-yellow
COL_BRI      = (255, 200, 0)     # gold
COL_MOUSE    = (100, 255, 100)   # green
COL_SYSTEM   = (255, 120, 80)    # orange
COL_DARK     = (12, 12, 28)
COL_WHITE    = (230, 230, 230)
COL_GRAY     = (100, 100, 100)


def _alpha_rect(frame, x1, y1, x2, y2, color, alpha=0.55):
    """Draw a semi-transparent filled rectangle."""
    overlay = frame.copy()
    cv2.rectangle(overlay, (x1, y1), (x2, y2), color, -1)
    cv2.addWeighted(overlay, alpha, frame, 1 - alpha, 0, frame)


def _vertical_bar(frame, x, y, bar_h, bar_w, pct, fill_col, label, val_str):
    """Draw a vertical progress bar with label."""
    _alpha_rect(frame, x, y, x + bar_w, y + bar_h, (30, 30, 50), 0.7)
    filled = int(bar_h * pct / 100)
    if filled > 0:
        cv2.rectangle(frame, (x, y + bar_h - filled), (x + bar_w, y + bar_h), fill_col, -1)
    cv2.rectangle(frame, (x, y), (x + bar_w, y + bar_h), COL_GRAY, 1)
    # Label above
    cv2.putText(frame, label,   (x - 2, y - 8),        cv2.FONT_HERSHEY_SIMPLEX, 0.45, fill_col, 1)
    # Value below
    cv2.putText(frame, val_str, (x - 2, y + bar_h + 16), cv2.FONT_HERSHEY_SIMPLEX, 0.45, fill_col, 1)


def draw_hud(frame, gesture: str, mode: str, vol_pct: int,
             bri_pct: int, fps: int, action_msg: str = ""):
    h, w = frame.shape[:2]

    # ── Top bar ──────────────────────────────────────────────────────────
    _alpha_rect(frame, 0, 0, w, 68, COL_DARK, 0.70)
    cv2.line(frame, (0, 68), (w, 68), COL_ACCENT, 1)

    # Mode icon
    mode_col = COL_MOUSE if "Mouse" in mode else COL_SYSTEM if "System" in mode else COL_GRAY
    cv2.putText(frame, mode,    (10, 24),  cv2.FONT_HERSHEY_SIMPLEX, 0.6,  mode_col,   2)
    cv2.putText(frame, gesture, (10, 52),  cv2.FONT_HERSHEY_SIMPLEX, 0.7,  COL_ACCENT, 2)

    # FPS (top-right)
    fps_col = (0, 255, 80) if fps >= 25 else (0, 180, 255) if fps >= 15 else (0, 80, 255)
    cv2.putText(frame, f"FPS {fps}", (w - 110, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.65, fps_col, 2)

    # ── Volume bar (left side) ────────────────────────────────────────────
    bar_h, bar_w = 180, 22
    bar_y = h // 2 - bar_h // 2
    _vertical_bar(frame, 18, bar_y, bar_h, bar_w, vol_pct, COL_VOL, "VOL", f"{vol_pct}%")

    # ── Brightness bar (right side) ───────────────────────────────────────
    _vertical_bar(frame, w - 42, bar_y, bar_h, bar_w, bri_pct, COL_BRI, "BRI", f"{bri_pct}%")

    # ── Action message (centre, temporary) ───────────────────────────────
    if action_msg:
        txt_size = cv2.getTextSize(action_msg, cv2.FONT_HERSHEY_SIMPLEX, 1.1, 3)[0]
        tx = (w - txt_size[0]) // 2
        ty = h // 2 + 60
        _alpha_rect(frame, tx - 14, ty - txt_size[1] - 10, tx + txt_size[0] + 14, ty + 14,
                    COL_DARK, 0.75)
        cv2.putText(frame, action_msg, (tx, ty), cv2.FONT_HERSHEY_SIMPLEX, 1.1, COL_ACCENT, 3)

    # ── Bottom help strip ─────────────────────────────────────────────────
    _alpha_rect(frame, 0, h - 26, w, h, COL_DARK, 0.65)
    help_txt = "Q=Quit | R.Hand=Mouse | L.Hand=System  |  ✌️+Pinky=Screenshot | 🤘=TaskMgr | 👍=Lock"
    cv2.putText(frame, help_txt, (8, h - 8), cv2.FONT_HERSHEY_SIMPLEX, 0.38, COL_GRAY, 1)


def draw_gesture_guide(frame):
    """Show a quick reference card on the right side of the frame."""
    h, w = frame.shape[:2]
    gx = w - 280
    _alpha_rect(frame, gx, 76, w - 4, h - 30, COL_DARK, 0.80)
    cv2.putText(frame, "GESTURE GUIDE", (gx + 8, 100),
                cv2.FONT_HERSHEY_SIMPLEX, 0.5, COL_ACCENT, 1)

    lines_r = [
        ("RIGHT HAND (Mouse)", COL_MOUSE),
        ("  ☝ Index up      → Move cursor", COL_WHITE),
        ("  ☝ Index+Thumb   → Left Click", COL_WHITE),
        ("  🖕 Mid+Thumb     → Right Click", COL_WHITE),
        ("  ✌ Index+Middle  → 2-finger Scroll", COL_WHITE),
    ]
    lines_l = [
        ("LEFT HAND (System)", COL_SYSTEM),
        ("  Palm WIDE     → Vol UP", COL_WHITE),
        ("  Palm CLOSE    → Vol DOWN", COL_WHITE),
        ("  2 fingers     → Brightness", COL_WHITE),
        ("  Index only ☝️  → Play/Pause", COL_WHITE),
        ("  Fist          → Mute", COL_WHITE),
        ("  3 (idx+mid+rg)→ Prev Track", COL_WHITE),
        ("  3 (mid+rg+pi) → Next Track", COL_WHITE),
        ("  ✌️+Pinky       → Screenshot", COL_WHITE),
        ("  Rock 🤘        → Task Mgr", COL_WHITE),
    ]

    y = 118
    for txt, col in lines_r + [("", COL_GRAY)] + lines_l:
        cv2.putText(frame, txt, (gx + 8, y), cv2.FONT_HERSHEY_SIMPLEX, 0.36, col, 1)
        y += 18
