#!/usr/bin/env python3
"""
Test just the login window functionality.
"""

import tkinter as tk
from tkinter import ttk
import sys
import os

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def test_login_window_creation():
    """Test creating the login window without dependencies."""
    print("Testing login window creation...")

    try:
        # Create main window (hidden like in the app)
        root = tk.Tk()
        root.title("Main Window")
        root.withdraw()  # Hide it

        # Create login window
        login_window = tk.Toplevel(root)
        login_window.title("Test Login")
        login_window.geometry("400x250")
        login_window.transient(root)
        login_window.grab_set()

        # Add basic content
        frame = ttk.Frame(login_window, padding="20")
        frame.pack(fill=tk.BOTH, expand=True)

        title_label = ttk.Label(frame, text="🔐 Test Login", font=("Arial", 16, "bold"))
        title_label.pack(pady=(0, 20))

        password_label = ttk.Label(frame, text="Password:")
        password_label.pack()

        password_entry = ttk.Entry(frame, show="*", width=30)
        password_entry.pack(pady=10)
        password_entry.focus_set()

        def on_login():
            print("Login clicked!")
            root.quit()

        def on_cancel():
            print("Cancel clicked!")
            root.quit()

        button_frame = ttk.Frame(frame)
        button_frame.pack(pady=20)

        login_btn = ttk.Button(button_frame, text="Login", command=on_login)
        login_btn.pack(side=tk.LEFT, padx=(0, 10))

        cancel_btn = ttk.Button(button_frame, text="Cancel", command=on_cancel)
        cancel_btn.pack(side=tk.LEFT)

        # Handle window close
        login_window.protocol("WM_DELETE_WINDOW", on_cancel)

        print("Starting mainloop...")
        root.mainloop()
        print("Mainloop ended")

    except Exception as e:
        print(f"Error creating login window: {e}")
        import traceback

        traceback.print_exc()


def test_with_actual_login_window():
    """Test with the actual LoginWindow class."""
    print("Testing with actual LoginWindow class...")

    try:
        # Try to import the actual login window
        from vaultv2.login_window import LoginWindow

        root = tk.Tk()
        root.withdraw()

        def on_success(key):
            print(f"Login successful! Key length: {len(key)}")
            root.quit()

        print("Creating LoginWindow...")
        login_window = LoginWindow(root, on_success)

        print("Starting mainloop...")
        root.mainloop()
        print("Mainloop ended")

    except ImportError as e:
        print(f"Could not import LoginWindow: {e}")
        print("This is expected if dependencies are not installed")
    except Exception as e:
        print(f"Error with actual LoginWindow: {e}")
        import traceback

        traceback.print_exc()


if __name__ == "__main__":
    print("Login Window Test")
    print("1. Test basic login window")
    print("2. Test actual LoginWindow class")

    choice = input("Choose test (1 or 2): ").strip()

    if choice == "1":
        test_login_window_creation()
    elif choice == "2":
        test_with_actual_login_window()
    else:
        print("Invalid choice")
