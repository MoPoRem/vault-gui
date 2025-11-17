"""
SSH Launcher utilities for the Vault GUI application.
Provides cross-platform SSH and PuTTY launching capabilities with clipboard integration.
"""

import os
import subprocess
import multiprocessing
import platform
import pyperclip
from typing import Dict, Optional


class SSHLauncher:
    """Handles SSH connection launching across different platforms."""

    def __init__(self):
        self.platform = self._detect_platform()

    def _detect_platform(self) -> str:
        """Detect the current operating system platform."""
        system = platform.system().lower()
        if system == "windows":
            return "windows"
        elif system == "darwin":
            return "macos"
        elif system == "linux":
            return "linux"
        else:
            return "unknown"

    def copy_to_clipboard(self, text: str) -> bool:
        """
        Copy text to system clipboard.

        Args:
            text: Text to copy to clipboard

        Returns:
            bool: True if successful, False otherwise
        """
        try:
            pyperclip.copy(text)
            return True
        except Exception as e:
            print(f"Failed to copy to clipboard: {e}")
            return False

    def launch_ssh(self, server_details: Dict[str, str]) -> bool:
        """
        Launch SSH connection using system terminal.

        Args:
            server_details: Dictionary containing server connection details
                          Must include: Username, Host, Port, Password

        Returns:
            bool: True if launch was successful, False otherwise
        """
        try:
            # Copy password to clipboard first
            if not self.copy_to_clipboard(server_details["Password"]):
                print("Warning: Failed to copy password to clipboard")

            username = server_details["Username"]
            host = server_details["Host"]
            port = server_details["Port"]

            ssh_command = f"ssh {username}@{host} -p {port}"

            if self.platform == "windows":
                # Launch in new cmd window
                command = f"start cmd /k {ssh_command}"
                multiprocessing.Process(
                    target=subprocess.run, args=(command,), kwargs={"shell": True}
                ).start()

            elif self.platform == "macos":
                # Launch in Terminal.app
                command = f"open -a Terminal '{ssh_command}'"
                multiprocessing.Process(
                    target=subprocess.run, args=(command,), kwargs={"shell": True}
                ).start()

            elif self.platform == "linux":
                # Try gnome-terminal first, fallback to xterm
                try:
                    command = f"gnome-terminal -- {ssh_command}"
                    multiprocessing.Process(
                        target=subprocess.run, args=(command,), kwargs={"shell": True}
                    ).start()
                except FileNotFoundError:
                    # Fallback to xterm
                    command = f"xterm -e {ssh_command}"
                    multiprocessing.Process(
                        target=subprocess.run, args=(command,), kwargs={"shell": True}
                    ).start()
            else:
                print(f"SSH launching not supported on platform: {self.platform}")
                return False

            print(f"Launching SSH: {ssh_command}")
            return True

        except Exception as e:
            print(f"Failed to launch SSH: {e}")
            return False

    def launch_putty(
        self, server_details: Dict[str, str], use_session: bool = False
    ) -> bool:
        """
        Launch PuTTY connection (Windows only).

        Args:
            server_details: Dictionary containing server connection details
            use_session: If True, use saved session name instead of connection details

        Returns:
            bool: True if launch was successful, False otherwise
        """
        if self.platform != "windows":
            print("PuTTY launching is only supported on Windows")
            return False

        try:
            # Copy password to clipboard first
            if not self.copy_to_clipboard(server_details["Password"]):
                print("Warning: Failed to copy password to clipboard")

            if use_session:
                # Use saved PuTTY session
                putty_command = f'putty -load "{server_details["Name"]}"'
            else:
                # Use connection details directly
                username = server_details["Username"]
                host = server_details["Host"]
                port = server_details["Port"]
                putty_command = f"putty {username}@{host} -P {port}"

            # Check if PuTTY is available
            if not self._check_putty_available():
                print("PuTTY not found. Please install PuTTY or add it to your PATH.")
                return False

            multiprocessing.Process(
                target=subprocess.run, args=(putty_command,), kwargs={"shell": True}
            ).start()

            print(f"Launching PuTTY: {putty_command}")
            return True

        except Exception as e:
            print(f"Failed to launch PuTTY: {e}")
            return False

    def _check_putty_available(self) -> bool:
        """
        Check if PuTTY is available on the system.

        Returns:
            bool: True if PuTTY is available, False otherwise
        """
        try:
            # Use 'where' command on Windows to check if putty is in PATH
            if self.platform == "windows":
                result = subprocess.run(
                    ["where", "putty"],
                    capture_output=True,
                    timeout=5,
                    creationflags=subprocess.CREATE_NO_WINDOW,
                )
                return result.returncode == 0
            else:
                # Use 'which' command on Unix-like systems
                result = subprocess.run(
                    ["which", "putty"], capture_output=True, timeout=5
                )
                return result.returncode == 0
        except (
            subprocess.TimeoutExpired,
            FileNotFoundError,
            subprocess.SubprocessError,
        ):
            return False

    def _check_ssh_available(self) -> bool:
        """
        Check if SSH client is available on the system.

        Returns:
            bool: True if SSH is available, False otherwise
        """
        try:
            # Try to run ssh with help to check if it exists
            result = subprocess.run(["ssh", "-V"], capture_output=True, timeout=5)
            return True
        except (
            subprocess.TimeoutExpired,
            FileNotFoundError,
            subprocess.SubprocessError,
        ):
            return False

    def get_available_ssh_clients(self) -> Dict[str, bool]:
        """
        Get information about available SSH clients on the system.

        Returns:
            dict: Dictionary with client names as keys and availability as values
        """
        clients = {
            "ssh": self._check_ssh_available(),
        }

        if self.platform == "windows":
            clients["putty"] = self._check_putty_available()

        return clients

    def get_platform_info(self) -> Dict[str, str]:
        """
        Get platform information for debugging and display purposes.

        Returns:
            dict: Dictionary containing platform information
        """
        return {
            "platform": self.platform,
            "system": platform.system(),
            "release": platform.release(),
            "version": platform.version(),
        }


# Convenience functions for backward compatibility
def launch_ssh(server_details: Dict[str, str]) -> bool:
    """Launch SSH connection using default launcher."""
    launcher = SSHLauncher()
    return launcher.launch_ssh(server_details)


def launch_putty(server_details: Dict[str, str], use_session: bool = False) -> bool:
    """Launch PuTTY connection using default launcher."""
    launcher = SSHLauncher()
    return launcher.launch_putty(server_details, use_session)


def copy_to_clipboard(text: str) -> bool:
    """Copy text to clipboard using default launcher."""
    launcher = SSHLauncher()
    return launcher.copy_to_clipboard(text)
