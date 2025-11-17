"""
Test script for login error handling functionality.

This script demonstrates the error handling capabilities of the login window
including invalid password scenarios and user feedback.
"""

import tkinter as tk
from tkinter import messagebox
from login_window import LoginWindow


def on_login_success(encryption_key):
    """
    Callback function for successful authentication.

    Args:
        encryption_key: The derived encryption key from successful login
    """
    print("Login successful - this should only happen with correct password!")

    # Show success message
    root = tk.Tk()
    root.withdraw()
    messagebox.showinfo("Success", "Login successful with correct password!")
    root.destroy()


def test_error_handling():
    """Test the login error handling."""
    print("Testing login error handling...")
    print("This test will show the login window.")
    print("Try entering an incorrect password to see error handling.")
    print("The system will show an error message and allow retry.")
    print("Enter the correct master password to complete the test.")

    # Create login window with callback
    login_window = LoginWindow(callback=on_login_success)

    # Show the login window
    login_window.show()


if __name__ == "__main__":
    test_error_handling()
