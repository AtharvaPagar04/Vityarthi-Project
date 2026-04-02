"""
Hand Detector using MediaPipe.
Detects up to 2 hands and returns landmark data.
"""
import cv2
import mediapipe as mp


class HandDetector:
    def __init__(self, max_hands=2, detection_conf=0.8, tracking_conf=0.7):
        self.mp_hands = mp.solutions.hands
        self.mp_draw = mp.solutions.drawing_utils
        self.mp_styles = mp.solutions.drawing_styles
        self.hands = self.mp_hands.Hands(
            static_image_mode=False,
            max_num_hands=max_hands,
            min_detection_confidence=detection_conf,
            min_tracking_confidence=tracking_conf,
        )

    def find_hands(self, frame, draw=True):
        """
        Process frame and return list of hand dicts.
        NOTE: Frame should already be flipped (mirrored) before passing.

        Each hand dict contains:
          'type'    : 'Left' or 'Right' as seen by MediaPipe (after flip)
          'lms'     : list of 21 (pixel_x, pixel_y) tuples
          'lms_norm': list of 21 (norm_x, norm_y, norm_z) tuples
          'bbox'    : (x1, y1, x2, y2)
          'mp_lms'  : raw MediaPipe landmark object
        """
        h, w = frame.shape[:2]
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        rgb.flags.writeable = False
        results = self.hands.process(rgb)
        rgb.flags.writeable = True

        detected = []
        if results.multi_hand_landmarks:
            for i, hand_lms in enumerate(results.multi_hand_landmarks):
                label = results.multi_handedness[i].classification[0].label

                lms, lms_norm = [], []
                for lm in hand_lms.landmark:
                    lms.append((int(lm.x * w), int(lm.y * h)))
                    lms_norm.append((lm.x, lm.y, lm.z))

                xs = [p[0] for p in lms]
                ys = [p[1] for p in lms]
                bbox = (min(xs), min(ys), max(xs), max(ys))

                detected.append({
                    "type": label,
                    "lms": lms,
                    "lms_norm": lms_norm,
                    "bbox": bbox,
                    "mp_lms": hand_lms,
                })

                if draw:
                    self.mp_draw.draw_landmarks(
                        frame,
                        hand_lms,
                        self.mp_hands.HAND_CONNECTIONS,
                        self.mp_styles.get_default_hand_landmarks_style(),
                        self.mp_styles.get_default_hand_connections_style(),
                    )

        return detected
