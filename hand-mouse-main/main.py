"""
╔══════════════════════════════════════════════════════════╗
║         Hand Gesture System Controller                   ║
║   Control your PC using only your hands + webcam!        ║
╠══════════════════════════════════════════════════════════╣
║  RIGHT HAND → Mouse (move, click, scroll)                ║
║  LEFT  HAND → Volume, Brightness, Media, System          ║
╚══════════════════════════════════════════════════════════╝
Press  Q  to quit              Press  H  to toggle guide
"""
# Suppress noisy TensorFlow / MediaPipe logs before any imports
import os
os.environ["TF_CPP_MIN_LOG_LEVEL"]  = "3"
os.environ["TF_ENABLE_ONEDNN_OPTS"] = "0"
os.environ["GLOG_minloglevel"]       = "3"

import sys
import time
import cv2
import numpy as np
import pyautogui

# ── Local imports ────────────────────────────────────────────────────────────
from gestures.hand_detector import HandDetector
from gestures.classifier   import GestureClassifier
from controllers.volume_ctrl     import VolumeController
from controllers.brightness_ctrl import BrightnessController
from controllers.mouse_ctrl      import MouseController
from controllers.media_ctrl      import MediaController
from controllers.system_ctrl     import SystemController
from utils.smoother   import PointSmoother, Smoother
from utils.fps_counter import FPSCounter
from ui_overlay import draw_hud, draw_gesture_guide


# ═══════════════════════════════════════════════════════════════════════════
#  CONFIG
# ═══════════════════════════════════════════════════════════════════════════
CAM_INDEX    = 0          # Change to 1/2 if wrong camera opens
CAM_W, CAM_H = 1280, 720
FRAME_MARGIN = 120        # Pixels to ignore on each edge for mouse mapping
MIN_DIST     = 40         # Min hand spread (px) → 0%
MAX_DIST     = 280        # Max hand spread (px) → 100%  (thumb-tip to pinky-tip)


def main():
    print(__doc__)

    # ── Camera ───────────────────────────────────────────────────────────
    cap = cv2.VideoCapture(CAM_INDEX)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH,  CAM_W)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, CAM_H)
    cap.set(cv2.CAP_PROP_FPS, 60)

    if not cap.isOpened():
        print("❌ Could not open camera. Check CAM_INDEX in main.py")
        sys.exit(1)

    W = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    H = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    screen_w, screen_h = pyautogui.size()

    # ── Components ───────────────────────────────────────────────────────
    detector   = HandDetector(max_hands=2, detection_conf=0.8, tracking_conf=0.7)
    classifier = GestureClassifier()

    vol_ctrl   = VolumeController()
    bri_ctrl   = BrightnessController()
    mouse_ctrl = MouseController()
    media_ctrl = MediaController()
    sys_ctrl   = SystemController()

    # Smoothers
    mouse_sm = PointSmoother(size=7)
    vol_sm   = Smoother(size=5)
    bri_sm   = Smoother(size=5)
    fps_cnt  = FPSCounter()

    # State
    vol_pct    = vol_ctrl.get_volume()
    bri_pct    = bri_ctrl.get_brightness()
    action_msg = ""
    msg_timer  = 0.0
    show_guide = False
    prev_scroll_y = None

    print("✅  Camera opened. Show your hands to begin!")
    print("    Press Q to quit | H to toggle gesture guide")

    # ═════════════════════════════════════════════════════════════════════
    #  MAIN LOOP
    # ═════════════════════════════════════════════════════════════════════
    while True:
        ret, frame = cap.read()
        if not ret:
            print("⚠️  Camera frame lost. Retrying…")
            continue

        # Mirror so it feels like a selfie / mirror
        frame = cv2.flip(frame, 1)

        # Detect both hands (draw skeleton on frame)
        hands = detector.find_hands(frame, draw=True)

        gesture = "No Hand"
        mode    = ""

        for hand in hands:
            htype   = hand["type"]    # "Left" or "Right" as seen by MediaPipe after flip
            lms     = hand["lms"]
            lms_n   = hand["lms_norm"]

            # ─────────────────────────────────────────────────────────────
            # After flip:
            #   MediaPipe "Left"  → user's RIGHT hand → MOUSE
            #   MediaPipe "Right" → user's LEFT  hand → SYSTEM
            # ─────────────────────────────────────────────────────────────

            if htype == "Left":
                # ── MOUSE HAND ──────────────────────────────────────────
                g, f, data = classifier.classify_mouse(lms, lms_n, htype)
                gesture, mode = g, "🖱️  Mouse"

                if g == "MOVE":
                    ix, iy = lms[8]   # index tip
                    mx = int(np.interp(ix, [FRAME_MARGIN, W - FRAME_MARGIN], [0, screen_w]))
                    my = int(np.interp(iy, [FRAME_MARGIN, H - FRAME_MARGIN], [0, screen_h]))
                    sx, sy = mouse_sm.smooth(mx, my)
                    mouse_ctrl.move(sx, sy)
                    # Show index tip dot
                    cv2.circle(frame, lms[8], 12, (100, 255, 100), cv2.FILLED)
                    prev_scroll_y = None

                elif g == "LEFT_CLICK":
                    # Index pinched to thumb → left click
                    ix, iy = lms[8]
                    mx = int(np.interp(ix, [FRAME_MARGIN, W - FRAME_MARGIN], [0, screen_w]))
                    my = int(np.interp(iy, [FRAME_MARGIN, H - FRAME_MARGIN], [0, screen_h]))
                    sx, sy = mouse_sm.smooth(mx, my)
                    mouse_ctrl.move(sx, sy)
                    if mouse_ctrl.left_click():
                        action_msg, msg_timer = "🖱 Left Click", time.time()
                    # Draw pinch indicator
                    cv2.line(frame, lms[8], lms[4], (0, 255, 120), 2)
                    cv2.circle(frame, lms[8], 14, (0, 255, 120), cv2.FILLED)
                    cv2.circle(frame, lms[4], 10, (0, 255, 120), cv2.FILLED)
                    prev_scroll_y = None

                elif g == "RIGHT_CLICK":
                    # Middle pinched to thumb → right click
                    if mouse_ctrl.right_click():
                        action_msg, msg_timer = "🖱 Right Click", time.time()
                    # Draw pinch indicator
                    cv2.line(frame, lms[12], lms[4], (80, 120, 255), 2)
                    cv2.circle(frame, lms[12], 14, (80, 120, 255), cv2.FILLED)
                    cv2.circle(frame, lms[4], 10, (80, 120, 255), cv2.FILLED)
                    prev_scroll_y = None

                elif g == "SCROLL":
                    # Index + middle both up → two-finger scroll
                    iy = lms[8][1]   # track index tip y
                    if prev_scroll_y is not None:
                        delta = prev_scroll_y - iy
                        if abs(delta) > 6:
                            mouse_ctrl.scroll(int(delta / 6))
                    prev_scroll_y = iy
                    # Draw two-finger indicator
                    cv2.line(frame, lms[8], lms[12], (255, 220, 50), 3)
                    cv2.circle(frame, lms[8],  10, (255, 220, 50), cv2.FILLED)
                    cv2.circle(frame, lms[12], 10, (255, 220, 50), cv2.FILLED)

                else:
                    prev_scroll_y = None

            elif htype == "Right":
                # ── SYSTEM HAND ─────────────────────────────────────────
                g, f, data = classifier.classify_system(lms, lms_n, htype)
                gesture, mode = g, "⚙️  System"

                if g == "VOLUME":
                    raw = np.interp(data, [MIN_DIST, MAX_DIST], [0, 100])
                    vol_pct = vol_sm.smooth(int(raw))
                    vol_ctrl.set_volume(vol_pct)
                    # Draw thumb-to-pinky spread line (shows hand stretch)
                    _COL_VOL = (0, 200, 255)
                    cv2.line(frame, lms[4], lms[20], _COL_VOL, 3)
                    for pt in (lms[4], lms[8], lms[12], lms[16], lms[20]):
                        cv2.circle(frame, pt, 9, _COL_VOL, cv2.FILLED)

                elif g == "BRIGHTNESS":
                    raw = np.interp(data, [MIN_DIST, MAX_DIST], [0, 100])
                    bri_pct = bri_sm.smooth(int(raw))
                    bri_ctrl.set_brightness(bri_pct)
                    cv2.line(frame, lms[8], lms[12], (255, 200, 0), 3)
                    for pt in (lms[8], lms[12]):
                        cv2.circle(frame, pt, 10, (255, 200, 0), cv2.FILLED)

                elif g == "MUTE":
                    vol_ctrl.toggle_mute()   # toggle returns new mute state; always show msg
                    action_msg, msg_timer = "🔇 Muted / Unmuted", time.time()

                elif g == "PLAY_PAUSE":
                    if media_ctrl.play_pause():
                        action_msg, msg_timer = "⏯  Play / Pause", time.time()

                elif g == "PREV_TRACK":
                    if media_ctrl.prev_track():
                        action_msg, msg_timer = "⏮  Previous Track", time.time()

                elif g == "NEXT_TRACK":
                    if media_ctrl.next_track():
                        action_msg, msg_timer = "⏭  Next Track", time.time()

                elif g == "SCREENSHOT":
                    path = sys_ctrl.screenshot()
                    if path:
                        action_msg, msg_timer = "📸 Screenshot Saved!", time.time()

                elif g == "TASK_MANAGER":
                    if sys_ctrl.open_task_manager():
                        action_msg, msg_timer = "📊 Task Manager Opened", time.time()

        # Clear old action message after 2.5 seconds
        if action_msg and time.time() - msg_timer > 2.5:
            action_msg = ""

        # ── Draw HUD ─────────────────────────────────────────────────────
        fps = fps_cnt.get()
        draw_hud(frame, gesture, mode, vol_pct, bri_pct, fps, action_msg)
        if show_guide:
            draw_gesture_guide(frame)

        cv2.imshow("✋  Hand Gesture System Controller", frame)

        # ── Key events ───────────────────────────────────────────────────
        key = cv2.waitKey(1) & 0xFF
        if key == ord("q"):
            print("👋 Bye!")
            break
        elif key == ord("h"):
            show_guide = not show_guide

    cap.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
