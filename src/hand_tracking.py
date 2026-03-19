"""
hand_tracking.py — Hand Tracking Module
========================================
Encapsulates MediaPipe hand-tracking logic in a reusable HandTracker class.
Detects hands in a video frame and returns landmark positions.

Uses the MediaPipe Tasks API (HandLandmarker) which is required for
mediapipe >= 0.10.x. The model file is downloaded automatically on first run.
"""

import os
import urllib.request

import cv2
import mediapipe as mp
from mediapipe.tasks.python import BaseOptions
from mediapipe.tasks.python.vision import (
    HandLandmarker,
    HandLandmarkerOptions,
    RunningMode,
)

# URL for the official MediaPipe hand-landmarker model (float16)
_MODEL_URL = (
    "https://storage.googleapis.com/mediapipe-models/"
    "hand_landmarker/hand_landmarker/float16/latest/hand_landmarker.task"
)
# Store the model next to this script
_MODEL_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "hand_landmarker.task")


def _ensure_model():
    """Download the hand-landmarker model if it is not already present."""
    if not os.path.exists(_MODEL_PATH):
        print(f"[HandTracker] Downloading model to {_MODEL_PATH} …")
        urllib.request.urlretrieve(_MODEL_URL, _MODEL_PATH)
        print("[HandTracker] Download complete.")


class HandTracker:
    """Wrapper around MediaPipe HandLandmarker for real-time hand detection."""

    def __init__(self, max_hands=1, detection_confidence=0.7, tracking_confidence=0.7):
        """
        Initialise the HandTracker.

        Args:
            max_hands (int): Maximum number of hands to detect.
            detection_confidence (float): Minimum confidence for detection (0–1).
            tracking_confidence (float): Minimum confidence for tracking (0–1).
        """
        # Ensure the model file exists
        _ensure_model()

        # Configure HandLandmarker in VIDEO mode (frame-by-frame with timestamps)
        options = HandLandmarkerOptions(
            base_options=BaseOptions(model_asset_path=_MODEL_PATH),
            running_mode=RunningMode.VIDEO,
            num_hands=max_hands,
            min_hand_detection_confidence=detection_confidence,
            min_hand_presence_confidence=detection_confidence,
            min_tracking_confidence=tracking_confidence,
        )
        self.landmarker = HandLandmarker.create_from_options(options)

        # Internal state
        self._frame_timestamp_ms = 0          # monotonically increasing timestamp
        self._last_result = None              # latest detection result
        self._landmark_positions = []         # cached pixel-coord list

        # Drawing helpers (connections list for rendering)
        self._HAND_CONNECTIONS = mp.solutions.hands.HAND_CONNECTIONS if hasattr(mp, "solutions") else self._default_connections()

    # ------------------------------------------------------------------
    # Public methods
    # ------------------------------------------------------------------

    def find_hands(self, frame, draw=True):
        """
        Detect hands in the given frame.

        Args:
            frame (numpy.ndarray): BGR image from OpenCV.
            draw (bool): If True, draw landmarks and connections on the frame.

        Returns:
            numpy.ndarray: The (possibly annotated) frame.
        """
        # Convert BGR → RGB as MediaPipe expects RGB
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb_frame)

        # Detect (timestamp must be monotonically increasing)
        self._frame_timestamp_ms += 33  # ~30 fps
        self._last_result = self.landmarker.detect_for_video(mp_image, self._frame_timestamp_ms)

        # Draw landmarks on every detected hand
        if draw and self._last_result.hand_landmarks:
            h, w, _ = frame.shape
            for hand_landmarks in self._last_result.hand_landmarks:
                # Draw landmark dots
                points = []
                for lm in hand_landmarks:
                    x, y = int(lm.x * w), int(lm.y * h)
                    points.append((x, y))
                    cv2.circle(frame, (x, y), 5, (0, 255, 0), cv2.FILLED)

                # Draw connections
                for connection in self._get_connections():
                    start_idx, end_idx = connection
                    if start_idx < len(points) and end_idx < len(points):
                        cv2.line(frame, points[start_idx], points[end_idx], (0, 255, 0), 2)

        return frame

    def get_landmark_positions(self, frame, hand_index=0):
        """
        Return pixel-coordinate positions of all 21 hand landmarks.

        Must be called after find_hands() so that detection results exist.

        Args:
            frame (numpy.ndarray): The same frame passed to find_hands().
            hand_index (int): Which detected hand to use (default: first hand).

        Returns:
            list[tuple[int, int, int]]: List of (landmark_id, x, y) tuples.
                                         Empty list if no hand is detected.
        """
        landmark_list = []

        if self._last_result and self._last_result.hand_landmarks:
            if hand_index < len(self._last_result.hand_landmarks):
                hand = self._last_result.hand_landmarks[hand_index]
                h, w, _ = frame.shape

                for lm_id, lm in enumerate(hand):
                    x = int(lm.x * w)
                    y = int(lm.y * h)
                    landmark_list.append((lm_id, x, y))

        return landmark_list

    # ------------------------------------------------------------------
    # Cleanup
    # ------------------------------------------------------------------

    def close(self):
        """Release MediaPipe resources."""
        self.landmarker.close()

    def __del__(self):
        """Ensure resources are freed when the object is garbage-collected."""
        try:
            self.close()
        except Exception:
            pass

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    @staticmethod
    def _default_connections():
        """Hand connections (21-landmark topology) when mp.solutions is unavailable."""
        return [
            (0, 1), (1, 2), (2, 3), (3, 4),          # Thumb
            (0, 5), (5, 6), (6, 7), (7, 8),          # Index finger
            (0, 9), (9, 10), (10, 11), (11, 12),     # Middle finger
            (0, 13), (13, 14), (14, 15), (15, 16),   # Ring finger
            (0, 17), (17, 18), (18, 19), (19, 20),   # Pinky
            (5, 9), (9, 13), (13, 17),                # Palm
        ]

    def _get_connections(self):
        """Return the hand-connection pairs for drawing."""
        return self._HAND_CONNECTIONS
