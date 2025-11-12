"""
Security Logger Module
Logs security events and unauthorized access attempts
"""

import os
import time
from datetime import datetime
from typing import Optional
import cv2


class SecurityLogger:
    """Logs security events to file and captures evidence"""

    def __init__(self, log_dir: str = "logs"):
        """
        Initialize the security logger

        Args:
            log_dir: Directory to store log files
        """
        self.log_dir = log_dir
        self.log_file = os.path.join(log_dir, "security.log")
        self.evidence_dir = os.path.join(log_dir, "evidence")

        # Create directories
        os.makedirs(self.log_dir, exist_ok=True)
        os.makedirs(self.evidence_dir, exist_ok=True)

        # Initialize log file
        if not os.path.exists(self.log_file):
            with open(self.log_file, 'w') as f:
                f.write("=== Ghost Mode Terminal Security Log ===\n")
                f.write(f"Log created: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                f.write("="*50 + "\n\n")

    def log_event(self, event_type: str, message: str, capture_frame: Optional[object] = None):
        """
        Log a security event

        Args:
            event_type: Type of event (AUTHORIZED, UNAUTHORIZED, GESTURE, ERROR, etc.)
            message: Event message
            capture_frame: Optional frame to save as evidence
        """
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        log_entry = f"[{timestamp}] [{event_type}] {message}\n"

        # Write to log file
        with open(self.log_file, 'a') as f:
            f.write(log_entry)

        # Also print to console for real-time monitoring
        if event_type == "UNAUTHORIZED":
            print(f"🚨 {log_entry.strip()}")
        elif event_type == "AUTHORIZED":
            print(f"✅ {log_entry.strip()}")
        elif event_type == "GESTURE":
            print(f"👋 {log_entry.strip()}")
        else:
            print(f"ℹ️  {log_entry.strip()}")

        # Capture evidence for unauthorized attempts
        if capture_frame is not None and event_type == "UNAUTHORIZED":
            self._save_evidence(capture_frame, timestamp)

    def _save_evidence(self, frame, timestamp: str):
        """
        Save frame as evidence

        Args:
            frame: Image frame to save
            timestamp: Timestamp string
        """
        try:
            # Create filename from timestamp
            filename = f"unauthorized_{timestamp.replace(':', '-').replace(' ', '_')}.jpg"
            filepath = os.path.join(self.evidence_dir, filename)

            # Save frame
            cv2.imwrite(filepath, frame)

            # Log evidence capture
            with open(self.log_file, 'a') as f:
                f.write(f"    └─ Evidence captured: {filename}\n")

        except Exception as e:
            print(f"⚠️  Failed to save evidence: {e}")

    def log_unauthorized_gesture(self, gesture: str, frame: Optional[object] = None):
        """
        Log an unauthorized gesture attempt

        Args:
            gesture: The gesture that was attempted
            frame: Optional frame to save as evidence
        """
        message = f"Unauthorized gesture attempt: {gesture} (Face not verified)"
        self.log_event("UNAUTHORIZED", message, capture_frame=frame)

    def log_authorized_action(self, gesture: str, action: str, user: str):
        """
        Log an authorized action

        Args:
            gesture: The gesture that triggered the action
            action: The action that was executed
            user: The verified user
        """
        message = f"User '{user}' performed gesture '{gesture}' → Action: {action}"
        self.log_event("AUTHORIZED", message)

    def log_face_verification(self, success: bool, user: Optional[str] = None):
        """
        Log face verification attempt

        Args:
            success: Whether verification was successful
            user: The verified user (if successful)
        """
        if success:
            message = f"Face verification successful: {user}"
            self.log_event("AUTHORIZED", message)
        else:
            message = "Face verification failed: Unknown user"
            self.log_event("UNAUTHORIZED", message)

    def log_panic_mode(self, user: str):
        """
        Log panic mode activation

        Args:
            user: The user who triggered panic mode
        """
        message = f"PANIC MODE ACTIVATED by {user}"
        self.log_event("PANIC", message)

    def log_system_start(self):
        """Log system startup"""
        message = "Ghost Mode Terminal started"
        self.log_event("SYSTEM", message)

    def log_system_stop(self):
        """Log system shutdown"""
        message = "Ghost Mode Terminal stopped"
        self.log_event("SYSTEM", message)

    def get_recent_logs(self, lines: int = 50) -> str:
        """
        Get recent log entries

        Args:
            lines: Number of lines to retrieve

        Returns:
            Recent log content
        """
        try:
            with open(self.log_file, 'r') as f:
                log_lines = f.readlines()
                return ''.join(log_lines[-lines:])
        except Exception as e:
            return f"Error reading logs: {e}"

    def get_unauthorized_count(self, hours: int = 24) -> int:
        """
        Get count of unauthorized attempts in the last N hours

        Args:
            hours: Number of hours to look back

        Returns:
            Count of unauthorized attempts
        """
        try:
            cutoff_time = time.time() - (hours * 3600)
            count = 0

            with open(self.log_file, 'r') as f:
                for line in f:
                    if "[UNAUTHORIZED]" in line:
                        # Extract timestamp and check if within window
                        try:
                            timestamp_str = line.split('[')[1].split(']')[0]
                            log_time = datetime.strptime(timestamp_str, '%Y-%m-%d %H:%M:%S').timestamp()
                            if log_time >= cutoff_time:
                                count += 1
                        except:
                            continue

            return count

        except Exception as e:
            print(f"⚠️  Error counting unauthorized attempts: {e}")
            return 0
