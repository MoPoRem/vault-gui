"""
Test script for login window functionality.

This script tests the login window integration and callback system
to ensure proper authentication flow.
"""

import tkinter as tk
from login_window import LoginWindow


def on_login_success(encryption_key):
    """
    Callback function for successful authentication.

    Args:
        encryption_key: The derived encryption key from successful login
    """
    print("Login successful!")
    print(f"Encryption key length: {len(encryption_key)} bytes")

    # Show success message
    root = tk.Tk()
    root.withdraw()  # Hide the root window

    import tkinter.messagebox as messagebox

    messagebox.showinfo(
        "Login Success",
        "Authentication successful!\n"
        f"Key length: {len(encryption_key)} bytes\n"
        "Login integration working correctly.",
    )

    root.destroy()


def test_login_window():
    """Test the login window functionality."""
    print("Testing login window...")

    # Create login window with callback
    login_window = LoginWindow(callback=on_login_success)

    # Show the login window
    login_window.show()


if __name__ == "__main__":
    test_login_window()
