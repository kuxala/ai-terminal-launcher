"""
Action Executor Module
Executes system commands based on recognized gestures
"""

import subprocess
import os
import sys
import platform
from typing import Dict, Optional
import pyautogui
import time


class ActionExecutor:
    """Executes actions triggered by gestures"""

    def __init__(self):
        """Initialize the action executor"""
        self.os_type = platform.system()
        self.last_action_time = {}
        self.cooldown_seconds = 2  # Prevent rapid repeated actions

        # Disable pyautogui failsafe for smoother operation
        pyautogui.FAILSAFE = True

    def execute_action(self, action_name: str, command: Optional[str] = None) -> bool:
        """
        Execute an action

        Args:
            action_name: Name of the action to execute
            command: Optional custom command to execute

        Returns:
            True if action executed successfully, False otherwise
        """
        # Check cooldown
        if not self._check_cooldown(action_name):
            return False

        try:
            if action_name == "launch_terminal":
                return self._launch_terminal(command)
            elif action_name == "open_notes":
                return self._open_notes(command)
            elif action_name == "vpn_toggle":
                return self._vpn_toggle(command)
            elif action_name == "screenshot":
                return self._take_screenshot()
            elif action_name == "panic_lock":
                return self._panic_lock()
            elif action_name == "decoy_shell":
                return self._decoy_shell()
            elif action_name == "custom_command":
                return self._execute_custom_command(command)
            else:
                print(f"⚠️  Unknown action: {action_name}")
                return False

        except Exception as e:
            print(f"❌ Action execution failed: {e}")
            return False

    def _check_cooldown(self, action_name: str) -> bool:
        """
        Check if action is in cooldown period

        Args:
            action_name: Name of the action

        Returns:
            True if action can be executed, False if in cooldown
        """
        current_time = time.time()
        last_time = self.last_action_time.get(action_name, 0)

        if current_time - last_time < self.cooldown_seconds:
            return False

        self.last_action_time[action_name] = current_time
        return True

    def _launch_terminal(self, command: Optional[str] = None) -> bool:
        """Launch terminal application"""
        if command:
            terminal_cmd = command
        else:
            # Auto-detect terminal based on OS
            if self.os_type == "Linux":
                # Try common Linux terminals
                terminals = ["gnome-terminal", "konsole", "xterm", "terminator", "alacritty"]
                for term in terminals:
                    if self._command_exists(term):
                        terminal_cmd = term
                        break
                else:
                    terminal_cmd = "x-terminal-emulator"
            elif self.os_type == "Darwin":  # macOS
                terminal_cmd = "open -a Terminal"
            elif self.os_type == "Windows":
                terminal_cmd = "start cmd"
            else:
                print(f"⚠️  Unsupported OS: {self.os_type}")
                return False

        subprocess.Popen(terminal_cmd, shell=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        print(f"✅ Launched terminal: {terminal_cmd}")
        return True

    def _open_notes(self, command: Optional[str] = None) -> bool:
        """Open notes application"""
        if command:
            notes_cmd = command
        else:
            # Auto-detect notes app based on OS
            if self.os_type == "Linux":
                editors = ["gedit", "kate", "mousepad", "nano", "vim"]
                for editor in editors:
                    if self._command_exists(editor):
                        notes_cmd = f"{editor} ~/secure_notes.txt"
                        break
                else:
                    notes_cmd = "xdg-open ~/secure_notes.txt"
            elif self.os_type == "Darwin":
                notes_cmd = "open -a TextEdit ~/secure_notes.txt"
            elif self.os_type == "Windows":
                notes_cmd = "notepad secure_notes.txt"
            else:
                return False

        subprocess.Popen(notes_cmd, shell=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        print(f"✅ Opened notes: {notes_cmd}")
        return True

    def _vpn_toggle(self, command: Optional[str] = None) -> bool:
        """Toggle VPN connection"""
        if command:
            vpn_cmd = command
        else:
            print("⚠️  No VPN command configured. Please set custom command in config.")
            print("💡 Example: 'nmcli con up MyVPN' or 'nmcli con down MyVPN'")
            return False

        subprocess.Popen(vpn_cmd, shell=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        print(f"✅ VPN toggle executed: {vpn_cmd}")
        return True

    def _take_screenshot(self) -> bool:
        """Take a screenshot"""
        try:
            timestamp = time.strftime("%Y%m%d-%H%M%S")
            filename = f"screenshot_{timestamp}.png"

            # Create screenshots directory if it doesn't exist
            screenshots_dir = os.path.expanduser("~/Pictures/GhostMode")
            os.makedirs(screenshots_dir, exist_ok=True)

            filepath = os.path.join(screenshots_dir, filename)

            # Take screenshot
            screenshot = pyautogui.screenshot()
            screenshot.save(filepath)

            print(f"✅ Screenshot saved: {filepath}")
            return True

        except Exception as e:
            print(f"❌ Screenshot failed: {e}")
            return False

    def _panic_lock(self) -> bool:
        """Emergency lock screen"""
        if self.os_type == "Linux":
            # Try multiple lock commands
            lock_commands = [
                "gnome-screensaver-command -l",
                "xdg-screensaver lock",
                "loginctl lock-session",
                "dm-tool lock"
            ]
            for cmd in lock_commands:
                try:
                    subprocess.run(cmd, shell=True, check=True)
                    print("🔒 Screen locked!")
                    return True
                except:
                    continue

        elif self.os_type == "Darwin":
            subprocess.run("pmset displaysleepnow", shell=True)
            print("🔒 Screen locked!")
            return True

        elif self.os_type == "Windows":
            subprocess.run("rundll32.exe user32.dll,LockWorkStation", shell=True)
            print("🔒 Screen locked!")
            return True

        print("❌ Failed to lock screen")
        return False

    def _decoy_shell(self) -> bool:
        """Launch a decoy shell with fake output"""
        if self.os_type == "Linux":
            # Create a fake Hollywood-style hacker terminal
            decoy_cmd = 'gnome-terminal -- bash -c "echo \\"System Breach Detected\\"; echo \\"Initializing Countermeasures...\\"; sleep 2; echo \\"Access Denied\\"; sleep 2; exit"'
            subprocess.Popen(decoy_cmd, shell=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            print("🎭 Decoy shell launched!")
            return True

        elif self.os_type == "Darwin":
            decoy_cmd = 'osascript -e \'tell application "Terminal" to do script "echo \\"Security Alert: Unauthorized Access\\"; sleep 2; exit"\''
            subprocess.Popen(decoy_cmd, shell=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            print("🎭 Decoy shell launched!")
            return True

        print("⚠️  Decoy shell not configured for this OS")
        return False

    def _execute_custom_command(self, command: str) -> bool:
        """Execute a custom shell command"""
        if not command:
            print("⚠️  No command provided")
            return False

        subprocess.Popen(command, shell=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        print(f"✅ Executed custom command: {command}")
        return True

    def _command_exists(self, command: str) -> bool:
        """Check if a command exists in PATH"""
        try:
            subprocess.run(
                f"which {command}",
                shell=True,
                check=True,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL
            )
            return True
        except:
            return False
