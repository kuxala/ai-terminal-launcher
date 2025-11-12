"""
Configuration Manager Module
Loads and manages gesture-to-action mappings
"""

import json
import os
from typing import Dict, Optional, Any


class ConfigManager:
    """Manages configuration for gesture-to-action mappings"""

    def __init__(self, config_file: str = "config/gestures.json"):
        """
        Initialize the configuration manager

        Args:
            config_file: Path to the configuration file
        """
        self.config_file = config_file
        self.config = self._load_config()

    def _load_config(self) -> Dict:
        """
        Load configuration from file

        Returns:
            Configuration dictionary
        """
        if not os.path.exists(self.config_file):
            print(f"⚠️  Config file not found: {self.config_file}")
            return self._get_default_config()

        try:
            with open(self.config_file, 'r') as f:
                config = json.load(f)
            print(f"✅ Configuration loaded from {self.config_file}")
            return config
        except Exception as e:
            print(f"❌ Error loading config: {e}")
            return self._get_default_config()

    def _get_default_config(self) -> Dict:
        """
        Get default configuration

        Returns:
            Default configuration dictionary
        """
        return {
            "gestures": {
                "open_palm": {
                    "action": "launch_terminal",
                    "command": None,
                    "description": "Launch terminal",
                    "enabled": True,
                    "require_hand": "Right"
                },
                "peace_sign": {
                    "action": "open_notes",
                    "command": None,
                    "description": "Open notes",
                    "enabled": True,
                    "require_hand": None
                }
            },
            "settings": {
                "gesture_confidence_threshold": 0.7,
                "face_verification_threshold": 0.6,
                "verification_interval_seconds": 30,
                "action_cooldown_seconds": 2,
                "camera_index": 0,
                "enable_unauthorized_logging": True,
                "enable_evidence_capture": True
            }
        }

    def get_action_for_gesture(self, gesture: str, hand: str) -> Optional[Dict[str, Any]]:
        """
        Get action configuration for a gesture

        Args:
            gesture: Gesture name
            hand: Hand that performed the gesture ("Left" or "Right")

        Returns:
            Action configuration or None if not found/disabled
        """
        gestures = self.config.get("gestures", {})
        gesture_config = gestures.get(gesture)

        if not gesture_config:
            return None

        # Check if gesture is enabled
        if not gesture_config.get("enabled", False):
            return None

        # Check hand requirement
        require_hand = gesture_config.get("require_hand")
        if require_hand and require_hand != hand:
            return None

        return gesture_config

    def get_setting(self, key: str, default: Any = None) -> Any:
        """
        Get a setting value

        Args:
            key: Setting key
            default: Default value if not found

        Returns:
            Setting value
        """
        return self.config.get("settings", {}).get(key, default)

    def save_config(self) -> bool:
        """
        Save current configuration to file

        Returns:
            True if successful, False otherwise
        """
        try:
            # Create config directory if it doesn't exist
            os.makedirs(os.path.dirname(self.config_file), exist_ok=True)

            with open(self.config_file, 'w') as f:
                json.dump(self.config, f, indent=2)

            print(f"✅ Configuration saved to {self.config_file}")
            return True

        except Exception as e:
            print(f"❌ Error saving config: {e}")
            return False

    def enable_gesture(self, gesture: str):
        """Enable a gesture"""
        if gesture in self.config["gestures"]:
            self.config["gestures"][gesture]["enabled"] = True

    def disable_gesture(self, gesture: str):
        """Disable a gesture"""
        if gesture in self.config["gestures"]:
            self.config["gestures"][gesture]["enabled"] = False

    def set_gesture_command(self, gesture: str, command: str):
        """Set custom command for a gesture"""
        if gesture in self.config["gestures"]:
            self.config["gestures"][gesture]["command"] = command

    def list_gestures(self) -> Dict[str, Dict]:
        """
        List all configured gestures

        Returns:
            Dictionary of gesture configurations
        """
        return self.config.get("gestures", {})

    def print_gestures(self):
        """Print all configured gestures in a readable format"""
        print("\n" + "="*60)
        print("👋 CONFIGURED GESTURES")
        print("="*60)

        gestures = self.list_gestures()
        for gesture_name, gesture_config in gestures.items():
            status = "✅ Enabled" if gesture_config.get("enabled") else "❌ Disabled"
            hand = gesture_config.get("require_hand", "Any")
            action = gesture_config.get("action", "N/A")
            description = gesture_config.get("description", "No description")

            print(f"\n{gesture_name.upper()}")
            print(f"  Status: {status}")
            print(f"  Hand: {hand}")
            print(f"  Action: {action}")
            print(f"  Description: {description}")

            custom_cmd = gesture_config.get("command")
            if custom_cmd:
                print(f"  Command: {custom_cmd}")

        print("\n" + "="*60 + "\n")
