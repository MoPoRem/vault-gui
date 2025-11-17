#!/usr/bin/env python3
"""
Step-by-step version to identify the issue.
"""

import tkinter as tk
from tkinter import ttk, messagebox
import sys
import os

# Add parent directory to path to import from root
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def test_step_1():
    """Test basic window creation like the working debug version."""
    print("Step 1: Basic window creation")

    root = tk.Tk()
    root.title("Step 1 - Basic Window")
    root.geometry("400x300")

    label = ttk.Label(root, text="Step 1: Basic window works")
    label.pack(expand=True)

    button = ttk.Button(root, text="Close", command=root.quit)
    button.pack(pady=10)

    root.mainloop()


def test_step_2():
    """Test with hidden main window and Toplevel (like login flow)."""
    print("Step 2: Hidden main + Toplevel window")

    root = tk.Tk()
    root.withdraw()  # Hide main window like in the app

    # Create toplevel window
    top = tk.Toplevel(root)
    top.title("Step 2 - Toplevel Window")
    top.geometry("400x300")
    top.transient(root)
    top.grab_set()

    label = ttk.Label(top, text="Step 2: Toplevel window")
    label.pack(expand=True)

    def close_app():
        root.quit()

    button = ttk.Button(top, text="Close", command=close_app)
    button.pack(pady=10)

    top.protocol("WM_DELETE_WINDOW", close_app)

    root.mainloop()


def test_step_3():
    """Test importing the problematic modules."""
    print("Step 3: Testing imports")

    try:
        print("Importing login_window...")
        from vaultv2.login_window import LoginWindow

        print("✓ LoginWindow imported successfully")

        print("Importing server_manager...")
        from vaultv2.server_manager import ServerManager

        print("✓ ServerManager imported successfully")

        print("Importing ssh_launcher...")
        from vaultv2.ssh_launcher import SSHLauncher

        print("✓ SSHLauncher imported successfully")

        print("All imports successful - creating basic window")

        root = tk.Tk()
        root.title("Step 3 - With Imports")
        root.geometry("400x300")

        label = ttk.Label(root, text="Step 3: All imports successful")
        label.pack(expand=True)

        button = ttk.Button(root, text="Close", command=root.quit)
        button.pack(pady=10)

        root.mainloop()

    except ImportError as e:
        print(f"Import error: {e}")
        print("This is expected if dependencies are not installed")
    except Exception as e:
        print(f"Other error: {e}")
        import traceback

        traceback.print_exc()


def test_step_4():
    """Test creating actual LoginWindow."""
    print("Step 4: Creating actual LoginWindow")

    try:
        from vaultv2.login_window import LoginWindow

        root = tk.Tk()
        root.withdraw()

        def on_success(key):
            print("Login successful!")
            root.quit()

        login_window = LoginWindow(root, on_success)

        root.mainloop()

    except Exception as e:
        print(f"LoginWindow creation error: {e}")
        import traceback

        traceback.print_exc()


def main():
    print("Step-by-step GUI testing")
    print("1. Basic window")
    print("2. Hidden main + Toplevel")
    print("3. Test imports")
    print("4. Test actual LoginWindow")

    choice = input("Choose step (1-4): ").strip()

    if choice == "1":
        test_step_1()
    elif choice == "2":
        test_step_2()
    elif choice == "3":
        test_step_3()
    elif choice == "4":
        test_step_4()
    else:
        print("Invalid choice")


if __name__ == "__main__":
    main()
