#!/usr/bin/env python3
"""
Simple GUI test to isolate the issue.
"""

import tkinter as tk
from tkinter import ttk, messagebox
import sys
import os


def test_simple_window():
    """Test a simple window that should stay open."""
    print("Creating simple test window...")

    root = tk.Tk()
    root.title("Simple Test Window")
    root.geometry("400x300")

    # Add some content
    label = ttk.Label(root, text="This is a test window. It should stay open.")
    label.pack(pady=20)

    button = ttk.Button(root, text="Close", command=root.quit)
    button.pack(pady=10)

    print("Starting mainloop...")
    root.mainloop()
    print("Mainloop ended")


def test_login_style_window():
    """Test a window similar to the login window."""
    print("Creating login-style test window...")

    root = tk.Tk()
    root.withdraw()  # Hide main window like in the app

    # Create login window as Toplevel
    login_window = tk.Toplevel(root)
    login_window.title("Test Login Window")
    login_window.geometry("400x200")
    login_window.transient(root)
    login_window.grab_set()

    # Add content
    label = ttk.Label(login_window, text="Test Login Window")
    label.pack(pady=20)

    def on_close():
        print("Login window closing...")
        root.quit()

    login_window.protocol("WM_DELETE_WINDOW", on_close)

    button = ttk.Button(login_window, text="Login", command=on_close)
    button.pack(pady=10)

    print("Starting mainloop...")
    root.mainloop()
    print("Mainloop ended")


if __name__ == "__main__":
    print("GUI Test - Choose test:")
    print("1. Simple window test")
    print("2. Login-style window test")

    choice = input("Enter choice (1 or 2): ").strip()

    if choice == "1":
        test_simple_window()
    elif choice == "2":
        test_login_style_window()
    else:
        print("Invalid choice")
