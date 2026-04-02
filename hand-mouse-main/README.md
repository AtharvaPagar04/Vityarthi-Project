# ✋ Hand Gesture System Controller

> Control your entire PC with just your hands and a regular webcam — no extra hardware needed.

Built with **Python · OpenCV · MediaPipe · pycaw**

---

## What It Does

This app uses your webcam to track hand landmarks in real time and maps specific gestures to system actions:

- 🖱️ **Right hand** → Full mouse control (move, click, scroll)
- ⚙️ **Left hand** → Volume, brightness, media, and system shortcuts

---

## Gesture Reference

### 🖱️ Right Hand — Mouse (Trackpad Style)

| Gesture | Action |
|---------|--------|
| ☝️ Index finger up (alone) | Move cursor |
| 👌 Index tip pinches to thumb | **Left Click** |
| 🖕 Middle tip pinches to thumb | **Right Click** |
| ✌️ Index + Middle both up → move hand up/down | **Two-finger Scroll** |

### ⚙️ Left Hand — System Controls

| Gesture | Action |
|---------|--------|
| 🖐️ Open palm — stretch fingers **wide** | Volume **UP** |
| 🖐️ Open palm — bring fingers **together** | Volume **DOWN** |
| ✌️ Index + Middle spread | Brightness control |
| ☝️ Index finger only | ⏯ Play / Pause |
| ✊ Fist (all fingers down) | 🔇 Mute / Unmute |
| 3 fingers (index + middle + ring) | ⏮ Previous Track |
| 3 fingers (middle + ring + pinky) | ⏭ Next Track |
| ✌️ Peace + Pinky | 📸 Screenshot (saved to Desktop) |
| 🤘 Rock sign (thumb + pinky) | 📊 Open Task Manager |

---

## Setup (One Time Only)

### Option A — Double-click
Double-click **`setup.bat`** → installs all packages automatically.

### Option B — Terminal
```bash
pip install -r requirements.txt
```

**Requirements:** Python 3.8+ · Windows 10/11 · Any webcam

---

## Run

```bash
python main.py
```

---

## Keyboard Controls (While Running)

| Key | Action |
|-----|--------|
| `Q` | Quit |
| `H` | Toggle gesture guide overlay on screen |

---

## Tips for Best Results

| Tip | Why |
|-----|-----|
| Use in a **well-lit room** | Dark lighting reduces detection accuracy |
| Keep hand **30–60 cm** from camera | Too close or far = poor tracking |
| Right hand = mouse, Left hand = system | Keep this mental model |
| For volume: show full palm, then **stretch or squeeze** | Width of spread = volume level |
| For scroll: raise both index + middle, then **move hand up/down** | Like a laptop trackpad |
| For click: briefly **touch index tip to thumb tip** | Quick tap = single click |

---

## Project Structure

```
hand_controller/
├── main.py               ← Entry point — run this
├── requirements.txt      ← Python dependencies
├── setup.bat             ← One-click install (Windows)
├── .gitignore
├── PROJECT_REPORT.md     ← Full project report
├── ui_overlay.py         ← HUD drawing (bars, labels, guide)
├── gestures/
│   ├── hand_detector.py  ← MediaPipe Hands wrapper
│   └── classifier.py     ← Landmark → gesture mapping
├── controllers/
│   ├── mouse_ctrl.py     ← Cursor movement & clicks (PyAutoGUI)
│   ├── volume_ctrl.py    ← System volume (pycaw / Windows COM)
│   ├── brightness_ctrl.py← Monitor brightness (screen-brightness-control)
│   ├── media_ctrl.py     ← Play/Pause/Next/Prev (keyboard library)
│   └── system_ctrl.py    ← Screenshot, Task Manager (pyautogui + subprocess)
└── utils/
    ├── smoother.py       ← Moving-average filter (removes cursor jitter)
    └── fps_counter.py    ← Frame rate measurement
```

---

## Tech Stack

| Library | Purpose |
|---------|---------|
| `opencv-python` | Webcam capture + frame drawing |
| `mediapipe` | Hand landmark detection (21 points per hand) |
| `pyautogui` | Mouse movement, clicks, screenshots |
| `pycaw` | Windows Core Audio volume control |
| `screen-brightness-control` | Monitor brightness via WMI |
| `keyboard` | Media key simulation |
| `numpy` | Coordinate math and interpolation |

---

## How It Works (Brief)

1. Webcam frame is **flipped horizontally** (mirror view)
2. **MediaPipe** detects up to 2 hands and returns 21 landmarks each
3. A **GestureClassifier** checks which fingers are up and measures distances between key landmarks
4. After flip: MediaPipe `"Left"` → user's **right hand** → mouse  |  `"Right"` → user's **left hand** → system
5. Cursor position is **smoothed** over 7 frames to remove hand tremor
6. System actions execute with **cooldown timers** to prevent accidental repeated firing
7. A live **HUD overlay** shows volume bar, brightness bar, active gesture, and FPS

---

## Troubleshooting

| Problem | Fix |
|---------|-----|
| Camera doesn't open | Change `CAM_INDEX = 0` to `1` or `2` in `main.py` |
| Brightness control doesn't work | External monitors may not support software brightness |
| Cursor is jittery | Increase smoother size in `utils/smoother.py` (default: 7) |
| Click fires too often | Increase `_click_cd` in `controllers/mouse_ctrl.py` (default: 0.5s) |
| Gesture not detected | Improve room lighting; ensure hand is fully visible |
