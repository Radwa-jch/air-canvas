"""
Module 1: Hand Tracking
-----------------------
Detects hand landmarks using MediaPipe and exposes helper methods
to retrieve fingertip positions and check finger states.
"""

import cv2
import mediapipe as mp


class HandTracker:
    """
    Wraps MediaPipe Hands to provide easy landmark access.

    Parameters
    ----------
    max_hands       : maximum number of hands to detect
    detection_conf  : minimum detection confidence (0.0 – 1.0)
    tracking_conf   : minimum tracking confidence (0.0 – 1.0)
    """

    # MediaPipe landmark indices for fingertips and their PIP joints
    FINGERTIP_IDS = [4, 8, 12, 16, 20]   # thumb, index, middle, ring, pinky
    PIP_IDS       = [3, 6, 10, 14, 18]   # joints just below each tip

    def __init__(self, max_hands=1, detection_conf=0.8, tracking_conf=0.8):
        self.mp_hands   = mp.solutions.hands
        self.mp_draw    = mp.solutions.drawing_utils
        self.hands      = self.mp_hands.Hands(
            max_num_hands              = max_hands,
            min_detection_confidence   = detection_conf,
            min_tracking_confidence    = tracking_conf,
        )
        self.results    = None          # latest MediaPipe results
        self.landmarks  = []            # flat list of (x, y) pixel coords

    # ------------------------------------------------------------------
    # Core processing
    # ------------------------------------------------------------------

    def process(self, frame):
        """
        Run MediaPipe on *frame* (BGR).
        Populates self.landmarks for the first detected hand.
        Returns the annotated frame.
        """
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        self.results = self.hands.process(rgb)
        self.landmarks = []

        h, w = frame.shape[:2]

        if self.results.multi_hand_landmarks:
            hand = self.results.multi_hand_landmarks[0]          # first hand only
            self.mp_draw.draw_landmarks(
                frame, hand, self.mp_hands.HAND_CONNECTIONS,
                self.mp_draw.DrawingSpec(color=(0, 255, 0), thickness=2, circle_radius=4),
                self.mp_draw.DrawingSpec(color=(255, 255, 255), thickness=2),
            )
            for lm in hand.landmark:
                self.landmarks.append((int(lm.x * w), int(lm.y * h)))

        return frame

    # ------------------------------------------------------------------
    # Landmark helpers
    # ------------------------------------------------------------------

    def get_landmark(self, idx):
        """Return (x, y) for landmark *idx*, or None if not detected."""
        if self.landmarks and idx < len(self.landmarks):
            return self.landmarks[idx]
        return None

    def index_tip(self):
        """Return pixel position of the index-finger tip (landmark 8)."""
        return self.get_landmark(8)

    def middle_tip(self):
        """Return pixel position of the middle-finger tip (landmark 12)."""
        return self.get_landmark(12)

    def thumb_tip(self):
        """Return pixel position of the thumb tip (landmark 4)."""
        return self.get_landmark(4)

    # ------------------------------------------------------------------
    # Gesture helpers
    # ------------------------------------------------------------------

    def fingers_up(self):
        """
        Return a 5-element list [thumb, index, middle, ring, pinky].
        1 = finger extended, 0 = finger curled.
        """
        if not self.landmarks:
            return [0, 0, 0, 0, 0]

        up = []

        # Thumb: compare x-axis (works for right hand facing camera)
        up.append(1 if self.landmarks[4][0] < self.landmarks[3][0] else 0)

        # Other four fingers: tip y < PIP y  (higher on screen = lower y value)
        for tip, pip in zip(self.FINGERTIP_IDS[1:], self.PIP_IDS[1:]):
            up.append(1 if self.landmarks[tip][1] < self.landmarks[pip][1] else 0)

        return up

    def is_drawing_mode(self):
        """
        Drawing mode = only index finger is up.
        Used to decide whether to draw or just hover.
        """
        f = self.fingers_up()
        return f[1] == 1 and f[2] == 0

    def is_selection_mode(self):
        """
        Selection mode = index AND middle fingers are both up.
        Used to hover over UI buttons without drawing.
        """
        f = self.fingers_up()
        return f[1] == 1 and f[2] == 1
