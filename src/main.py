#!/usr/bin/env python3
"""
Ghost Mode Terminal - Main Application
Gesture-Activated, AI-Secured Terminal Launcher
"""

import cv2
import sys
import os
import time
from typing import Optional

# Import custom modules
from gesture_recognizer import GestureRecognizer
from face_verifier import FaceVerifier
from action_executor import ActionExecutor
from security_logger import SecurityLogger
from config_manager import ConfigManager


class GhostModeTerminal:
    """Main application class for Ghost Mode Terminal"""

    def __init__(self):
        """Initialize the Ghost Mode Terminal"""
        print("👻 Initializing Ghost Mode Terminal...")

        # Load configuration
        self.config = ConfigManager()

        # Initialize components
        self.gesture_recognizer = GestureRecognizer(
            min_detection_confidence=self.config.get_setting("gesture_confidence_threshold", 0.7)
        )

        self.face_verifier = FaceVerifier(
            threshold=self.config.get_setting("face_verification_threshold", 0.6)
        )

        self.action_executor = ActionExecutor()
        self.security_logger = SecurityLogger()

        # Camera setup
        self.camera_index = self.config.get_setting("camera_index", 0)
        self.cap = None

        # State
        self.running = False
        self.last_gesture = None
        self.last_gesture_time = 0

        # Log system start
        self.security_logger.log_system_start()

    def start(self):
        """Start the Ghost Mode Terminal"""
        # Check if authorized faces are registered
        if not self.face_verifier.has_authorized_faces():
            print("\n⚠️  WARNING: No authorized faces registered!")
            print("Please run 'python src/register_face.py' first to register your face.\n")
            response = input("Continue anyway? (y/N): ")
            if response.lower() != 'y':
                return

        # Open camera
        print(f"📷 Opening camera {self.camera_index}...")
        self.cap = cv2.VideoCapture(self.camera_index)

        if not self.cap.isOpened():
            print("❌ Failed to open camera!")
            return

        print("✅ Camera opened successfully")
        print("\n" + "="*60)
        print("👻 GHOST MODE TERMINAL ACTIVE")
        print("="*60)
        print("\nPerform gestures to trigger actions.")
        print("Press 'q' to quit, 'h' for help, 'c' to show config")
        print("="*60 + "\n")

        # Print configured gestures
        self.config.print_gestures()

        self.running = True

        try:
            self._main_loop()
        except KeyboardInterrupt:
            print("\n\n⚠️  Interrupted by user")
        finally:
            self.stop()

    def _main_loop(self):
        """Main processing loop"""
        frame_count = 0
        verification_frame_interval = 30  # Verify face every N frames

        while self.running:
            ret, frame = self.cap.read()

            if not ret:
                print("❌ Failed to read frame")
                break

            frame_count += 1

            # Mirror the frame for more intuitive interaction
            frame = cv2.flip(frame, 1)

            # Verify face periodically
            if frame_count % verification_frame_interval == 0:
                is_verified, user = self.face_verifier.verify_face(frame)

                if is_verified and user:
                    # Log successful verification (only once when state changes)
                    if not self.face_verifier.is_verified:
                        self.security_logger.log_face_verification(True, user)

            # Draw verification status
            frame = self.face_verifier.draw_verification_status(frame)

            # Process gestures
            frame, gesture_info = self.gesture_recognizer.process_frame(frame)

            if gesture_info:
                self._handle_gesture(gesture_info, frame)

            # Display frame
            cv2.imshow('Ghost Mode Terminal', frame)

            # Handle keyboard input
            key = cv2.waitKey(1) & 0xFF

            if key == ord('q'):
                print("\n👋 Exiting...")
                break
            elif key == ord('h'):
                self._show_help()
            elif key == ord('c'):
                self.config.print_gestures()
            elif key == ord('r'):
                print("🔄 Resetting verification...")
                self.face_verifier.reset_verification()

    def _handle_gesture(self, gesture_info: dict, frame):
        """
        Handle detected gesture

        Args:
            gesture_info: Dictionary containing gesture information
            frame: Current video frame
        """
        gesture = gesture_info['gesture']
        hand = gesture_info['hand']

        # Prevent duplicate processing
        current_time = time.time()
        if gesture == self.last_gesture and (current_time - self.last_gesture_time) < 1.0:
            return

        self.last_gesture = gesture
        self.last_gesture_time = current_time

        # Get action configuration for this gesture
        action_config = self.config.get_action_for_gesture(gesture, hand)

        if not action_config:
            # Gesture not configured or disabled
            return

        # Check if face is verified
        if not self.face_verifier.is_verified:
            # Unauthorized attempt
            self.security_logger.log_unauthorized_gesture(
                gesture,
                frame if self.config.get_setting("enable_evidence_capture", True) else None
            )
            print(f"🚨 UNAUTHORIZED: Gesture '{gesture}' blocked (face not verified)")
            return

        # Execute action
        action_name = action_config['action']
        command = action_config.get('command')

        print(f"\n{'='*60}")
        print(f"👋 Gesture detected: {gesture} ({hand} hand)")
        print(f"🎯 Executing action: {action_name}")
        print(f"{'='*60}\n")

        success = self.action_executor.execute_action(action_name, command)

        if success:
            self.security_logger.log_authorized_action(
                gesture,
                action_name,
                self.face_verifier.last_verified_name
            )

    def _show_help(self):
        """Show help information"""
        print("\n" + "="*60)
        print("👻 GHOST MODE TERMINAL - HELP")
        print("="*60)
        print("\nKeyboard Commands:")
        print("  q - Quit application")
        print("  h - Show this help")
        print("  c - Show configured gestures")
        print("  r - Reset face verification")
        print("\nGestures:")
        print("  Open Palm (✋) - Launch terminal")
        print("  Peace Sign (✌️) - Open notes")
        print("  Closed Fist (✊) - Toggle VPN")
        print("  Thumbs Up (👍) - Take screenshot")
        print("  Rock Sign (🤘) - Panic lock")
        print("  Vulcan Salute (🖖) - Decoy shell")
        print("\n" + "="*60 + "\n")

    def stop(self):
        """Stop the application and cleanup"""
        print("\n🧹 Cleaning up...")

        self.running = False

        if self.cap:
            self.cap.release()

        cv2.destroyAllWindows()

        self.gesture_recognizer.close()
        self.security_logger.log_system_stop()

        # Show session summary
        unauthorized_count = self.security_logger.get_unauthorized_count(hours=24)
        if unauthorized_count > 0:
            print(f"\n⚠️  {unauthorized_count} unauthorized attempt(s) in the last 24 hours")
            print(f"📋 Check logs: logs/security.log")

        print("\n👻 Ghost Mode Terminal stopped")


def main():
    """Main entry point"""
    print("""
    ╔═══════════════════════════════════════════════════════════╗
    ║                                                           ║
    ║              👻 GHOST MODE TERMINAL 👻                    ║
    ║                                                           ║
    ║        Gesture-Activated, AI-Secured Launcher             ║
    ║                                                           ║
    ╚═══════════════════════════════════════════════════════════╝
    """)

    app = GhostModeTerminal()
    app.start()


if __name__ == "__main__":
    main()
