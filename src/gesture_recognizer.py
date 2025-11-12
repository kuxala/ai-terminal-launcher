"""
Gesture Recognition Module
Uses MediaPipe Hands to detect and classify hand gestures
"""

import cv2
import mediapipe as mp
import numpy as np
from typing import Optional, Tuple, Dict
import math


class GestureRecognizer:
    """Recognizes hand gestures using MediaPipe Hands"""

    def __init__(self, min_detection_confidence: float = 0.7, min_tracking_confidence: float = 0.5):
        """
        Initialize the gesture recognizer

        Args:
            min_detection_confidence: Minimum confidence for hand detection
            min_tracking_confidence: Minimum confidence for hand tracking
        """
        self.mp_hands = mp.solutions.hands
        self.hands = self.mp_hands.Hands(
            static_image_mode=False,
            max_num_hands=2,
            min_detection_confidence=min_detection_confidence,
            min_tracking_confidence=min_tracking_confidence
        )
        self.mp_draw = mp.solutions.drawing_utils

        # Gesture history for temporal smoothing
        self.gesture_history = []
        self.history_size = 5

    def process_frame(self, frame: np.ndarray) -> Tuple[np.ndarray, Optional[Dict]]:
        """
        Process a video frame and detect gestures

        Args:
            frame: Input BGR image from camera

        Returns:
            Tuple of (annotated frame, gesture info dict or None)
        """
        # Convert BGR to RGB
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

        # Process the frame
        results = self.hands.process(rgb_frame)

        gesture_info = None

        if results.multi_hand_landmarks:
            for hand_landmarks, handedness in zip(results.multi_hand_landmarks, results.multi_handedness):
                # Draw hand landmarks
                self.mp_draw.draw_landmarks(
                    frame,
                    hand_landmarks,
                    self.mp_hands.HAND_CONNECTIONS
                )

                # Detect gesture
                hand_label = handedness.classification[0].label  # "Left" or "Right"
                gesture = self._classify_gesture(hand_landmarks)

                if gesture:
                    gesture_info = {
                        'gesture': gesture,
                        'hand': hand_label,
                        'confidence': handedness.classification[0].score
                    }

                    # Add text overlay
                    cv2.putText(
                        frame,
                        f"{hand_label}: {gesture}",
                        (10, 30),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        1,
                        (0, 255, 0),
                        2
                    )

        return frame, gesture_info

    def _classify_gesture(self, hand_landmarks) -> Optional[str]:
        """
        Classify the gesture based on hand landmarks

        Args:
            hand_landmarks: MediaPipe hand landmarks

        Returns:
            Gesture name or None
        """
        # Extract landmark positions
        landmarks = hand_landmarks.landmark

        # Get finger states (extended or not)
        fingers_extended = self._get_fingers_extended(landmarks)

        # Classify based on finger patterns
        gesture = self._match_gesture_pattern(fingers_extended, landmarks)

        # Add to history for smoothing
        self.gesture_history.append(gesture)
        if len(self.gesture_history) > self.history_size:
            self.gesture_history.pop(0)

        # Return most common gesture in history (temporal smoothing)
        if gesture and self.gesture_history.count(gesture) >= 3:
            return gesture

        return None

    def _get_fingers_extended(self, landmarks) -> Dict[str, bool]:
        """
        Determine which fingers are extended

        Args:
            landmarks: Hand landmarks

        Returns:
            Dictionary of finger states
        """
        # Finger tip and pip (proximal interphalangeal) indices
        finger_tips = [
            self.mp_hands.HandLandmark.THUMB_TIP,
            self.mp_hands.HandLandmark.INDEX_FINGER_TIP,
            self.mp_hands.HandLandmark.MIDDLE_FINGER_TIP,
            self.mp_hands.HandLandmark.RING_FINGER_TIP,
            self.mp_hands.HandLandmark.PINKY_TIP
        ]

        finger_pips = [
            self.mp_hands.HandLandmark.THUMB_IP,
            self.mp_hands.HandLandmark.INDEX_FINGER_PIP,
            self.mp_hands.HandLandmark.MIDDLE_FINGER_PIP,
            self.mp_hands.HandLandmark.RING_FINGER_PIP,
            self.mp_hands.HandLandmark.PINKY_PIP
        ]

        fingers = {
            'thumb': False,
            'index': False,
            'middle': False,
            'ring': False,
            'pinky': False
        }

        finger_names = ['thumb', 'index', 'middle', 'ring', 'pinky']

        for i, (tip, pip, name) in enumerate(zip(finger_tips, finger_pips, finger_names)):
            tip_y = landmarks[tip].y
            pip_y = landmarks[pip].y

            # For thumb, check x-coordinate instead
            if i == 0:
                tip_x = landmarks[tip].x
                pip_x = landmarks[pip].x
                fingers[name] = abs(tip_x - pip_x) > 0.05
            else:
                # Finger is extended if tip is above pip
                fingers[name] = tip_y < pip_y - 0.05

        return fingers

    def _match_gesture_pattern(self, fingers: Dict[str, bool], landmarks) -> Optional[str]:
        """
        Match finger pattern to known gestures

        Args:
            fingers: Dictionary of finger extension states
            landmarks: Hand landmarks for additional checks

        Returns:
            Gesture name or None
        """
        # Count extended fingers
        extended_count = sum(fingers.values())

        # Open Palm (all fingers extended)
        if extended_count == 5:
            return "open_palm"

        # Peace Sign (index and middle extended, others closed)
        if fingers['index'] and fingers['middle'] and not fingers['ring'] and not fingers['pinky']:
            return "peace_sign"

        # Closed Fist (no fingers extended)
        if extended_count == 0:
            return "closed_fist"

        # Thumbs Up (only thumb extended)
        if fingers['thumb'] and extended_count == 1:
            return "thumbs_up"

        # Pointing (only index extended)
        if fingers['index'] and extended_count == 1:
            return "pointing"

        # Rock Sign / Panic Gesture (index and pinky extended)
        if fingers['index'] and fingers['pinky'] and not fingers['middle'] and not fingers['ring']:
            return "rock_sign"

        # OK Sign (thumb and index forming circle)
        if self._is_ok_sign(landmarks):
            return "ok_sign"

        # Vulcan Salute (index+middle extended, ring+pinky extended, gap between)
        if fingers['index'] and fingers['middle'] and fingers['ring'] and fingers['pinky']:
            if self._is_vulcan_salute(landmarks):
                return "vulcan_salute"

        return None

    def _is_ok_sign(self, landmarks) -> bool:
        """Check if hand forms OK sign (thumb tip touching index tip)"""
        thumb_tip = landmarks[self.mp_hands.HandLandmark.THUMB_TIP]
        index_tip = landmarks[self.mp_hands.HandLandmark.INDEX_FINGER_TIP]

        distance = math.sqrt(
            (thumb_tip.x - index_tip.x)**2 +
            (thumb_tip.y - index_tip.y)**2
        )

        return distance < 0.05

    def _is_vulcan_salute(self, landmarks) -> bool:
        """Check if hand forms Vulcan salute (gap between middle and ring finger)"""
        middle_tip = landmarks[self.mp_hands.HandLandmark.MIDDLE_FINGER_TIP]
        ring_tip = landmarks[self.mp_hands.HandLandmark.RING_FINGER_TIP]

        distance = math.sqrt(
            (middle_tip.x - ring_tip.x)**2 +
            (middle_tip.y - ring_tip.y)**2
        )

        # Vulcan salute has a noticeable gap between middle and ring finger
        return distance > 0.08

    def reset_history(self):
        """Clear gesture history"""
        self.gesture_history = []

    def close(self):
        """Release resources"""
        self.hands.close()
