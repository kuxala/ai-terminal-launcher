"""
Face Verification Module
Uses DeepFace for secure face verification
"""

import cv2
import os
import numpy as np
from typing import Optional, Tuple, List
from deepface import DeepFace
import time


class FaceVerifier:
    """Verifies user identity using face recognition"""

    def __init__(self, authorized_faces_dir: str = "data/authorized_faces", threshold: float = 0.6):
        """
        Initialize the face verifier

        Args:
            authorized_faces_dir: Directory containing authorized face images
            threshold: Verification threshold (lower = stricter)
        """
        self.authorized_faces_dir = authorized_faces_dir
        self.threshold = threshold
        self.last_verification_time = 0
        self.verification_interval = 30  # Re-verify every 30 seconds
        self.is_verified = False
        self.last_verified_name = None

        # Create directory if it doesn't exist
        os.makedirs(self.authorized_faces_dir, exist_ok=True)

        # Load authorized faces
        self.authorized_faces = self._load_authorized_faces()

    def _load_authorized_faces(self) -> List[str]:
        """
        Load list of authorized face image paths

        Returns:
            List of image file paths
        """
        authorized = []
        if os.path.exists(self.authorized_faces_dir):
            for filename in os.listdir(self.authorized_faces_dir):
                if filename.lower().endswith(('.jpg', '.jpeg', '.png')):
                    filepath = os.path.join(self.authorized_faces_dir, filename)
                    authorized.append(filepath)

        return authorized

    def verify_face(self, frame: np.ndarray, force: bool = False) -> Tuple[bool, Optional[str]]:
        """
        Verify if the face in the frame matches an authorized face

        Args:
            frame: Input BGR image from camera
            force: Force verification even if within interval

        Returns:
            Tuple of (is_verified, matched_name or None)
        """
        current_time = time.time()

        # Check if we need to re-verify
        if not force and (current_time - self.last_verification_time) < self.verification_interval:
            return self.is_verified, self.last_verified_name

        # No authorized faces registered
        if not self.authorized_faces:
            print("⚠️  No authorized faces found. Please register a face first.")
            return False, None

        try:
            # Detect face in current frame
            face_objs = DeepFace.extract_faces(
                img_path=frame,
                detector_backend='opencv',
                enforce_detection=False
            )

            if not face_objs or len(face_objs) == 0:
                self.is_verified = False
                self.last_verified_name = None
                return False, None

            # Try to match against each authorized face
            for authorized_face_path in self.authorized_faces:
                try:
                    result = DeepFace.verify(
                        img1_path=frame,
                        img2_path=authorized_face_path,
                        model_name='Facenet',
                        detector_backend='opencv',
                        enforce_detection=False
                    )

                    if result['verified'] and result['distance'] < self.threshold:
                        # Extract name from filename
                        name = os.path.splitext(os.path.basename(authorized_face_path))[0]

                        self.is_verified = True
                        self.last_verified_name = name
                        self.last_verification_time = current_time

                        return True, name

                except Exception as e:
                    # Continue to next authorized face if this one fails
                    continue

            # No match found
            self.is_verified = False
            self.last_verified_name = None
            self.last_verification_time = current_time

            return False, None

        except Exception as e:
            print(f"Face verification error: {e}")
            return False, None

    def register_face(self, frame: np.ndarray, name: str) -> bool:
        """
        Register a new authorized face

        Args:
            frame: Input BGR image containing the face
            name: Name identifier for this face

        Returns:
            True if registration successful, False otherwise
        """
        try:
            # Detect face in frame
            face_objs = DeepFace.extract_faces(
                img_path=frame,
                detector_backend='opencv',
                enforce_detection=True
            )

            if not face_objs or len(face_objs) == 0:
                print("❌ No face detected in frame")
                return False

            # Save the face image
            filepath = os.path.join(self.authorized_faces_dir, f"{name}.jpg")
            cv2.imwrite(filepath, frame)

            # Reload authorized faces
            self.authorized_faces = self._load_authorized_faces()

            print(f"✅ Face registered successfully: {name}")
            return True

        except Exception as e:
            print(f"❌ Face registration failed: {e}")
            return False

    def draw_verification_status(self, frame: np.ndarray) -> np.ndarray:
        """
        Draw verification status on frame

        Args:
            frame: Input frame

        Returns:
            Frame with status overlay
        """
        if self.is_verified and self.last_verified_name:
            status_text = f"✓ Verified: {self.last_verified_name}"
            color = (0, 255, 0)  # Green
        else:
            status_text = "✗ Not Verified"
            color = (0, 0, 255)  # Red

        # Draw background rectangle
        cv2.rectangle(frame, (10, frame.shape[0] - 40), (300, frame.shape[0] - 10), (0, 0, 0), -1)

        # Draw status text
        cv2.putText(
            frame,
            status_text,
            (15, frame.shape[0] - 20),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.6,
            color,
            2
        )

        return frame

    def has_authorized_faces(self) -> bool:
        """Check if any authorized faces are registered"""
        return len(self.authorized_faces) > 0

    def reset_verification(self):
        """Reset verification state"""
        self.is_verified = False
        self.last_verified_name = None
        self.last_verification_time = 0
