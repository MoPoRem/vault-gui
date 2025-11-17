#!/usr/bin/env python3
"""
Simple version of main.py without database dependencies for testing.
"""

import tkinter as tk
from tkinter import ttk, messagebox
import sys
import os


class SimpleLoginWindow:
    """Simple login window for testing."""

    def __init__(self, parent=None, callback=None):
        self.parent = parent
        self.callback = callback

        # Create login window
        self.window = tk.Toplevel(parent) if parent else tk.Tk()
        self.window.title("Vault Login - Test")
        self.window.geometry("450x250")
        self.window.resizable(True, False)

        # Center the window
        self.center_window()

        # Make window modal and visible
        if parent:
            self.window.transient(parent)
            self.window.grab_set()

        # Ensure window stays visible
        self.window.lift()
        self.window.attributes("-topmost", True)
        self.window.after(2000, lambda: self.window.attributes("-topmost", False))

        # Handle window closing
        self.window.protocol("WM_DELETE_WINDOW", self.on_cancel_click)

        # Create GUI elements
        self.create_widgets()

        print("Login window created and should be visible")

    def center_window(self):
        """Center the login window on screen."""
        self.window.update_idletasks()
        width = self.window.winfo_reqwidth()
        height = self.window.winfo_reqheight()

        screen_width = self.window.winfo_screenwidth()
        screen_height = self.window.winfo_screenheight()

        x = (screen_width // 2) - (width // 2)
        y = (screen_height // 2) - (height // 2)

        self.window.geometry(f"{width}x{height}+{x}+{y}")

    def create_widgets(self):
        """Create login form widgets."""
        main_frame = ttk.Frame(self.window, padding="25")
        main_frame.pack(fill=tk.BOTH, expand=True)

        # Title
        title_label = ttk.Label(
            main_frame, text="🔐 Vault Login (Test)", font=("Arial", 16, "bold")
        )
        title_label.pack(pady=(0, 20))

        # Password field
        ttk.Label(main_frame, text="Master Password:").pack()

        self.password_var = tk.StringVar()
        self.password_entry = ttk.Entry(
            main_frame, textvariable=self.password_var, show="*", width=30
        )
        self.password_entry.pack(pady=10)
        self.password_entry.focus_set()

        # Buttons
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(pady=20)

        login_btn = ttk.Button(button_frame, text="Login", command=self.on_login_click)
        login_btn.pack(side=tk.LEFT, padx=(0, 10))

        cancel_btn = ttk.Button(
            button_frame, text="Cancel", command=self.on_cancel_click
        )
        cancel_btn.pack(side=tk.LEFT)

        # Bind Enter key
        self.window.bind("<Return>", lambda e: self.on_login_click())

    def on_login_click(self):
        """Handle login button click."""
        password = self.password_var.get()
        print(f"Login attempted with password: {'*' * len(password)}")

        if password:
            print("Login successful (test mode)")
            if self.callback:
                self.callback(
                    b"test_key_12345678901234567890123456789012"
                )  # 32-byte test key
            self.window.destroy()
        else:
            messagebox.showerror("Error", "Please enter a password", parent=self.window)

    def on_cancel_click(self):
        """Handle cancel or window close."""
        print("Login cancelled")
        if self.parent:
            self.parent.quit()
        else:
            self.window.quit()
        sys.exit(0)


class SimpleMainApp:
    """Simple main application for testing."""

    def __init__(self):
        self.root = None
        self.encryption_key = None
        self.login_window = None

    def run(self):
        """Start the application."""
        try:
            print("Starting simple main application...")

            self.root = tk.Tk()
            self.root.title("Vault - Server Manager (Test)")
            self.root.geometry("800x600")
            self.root.withdraw()  # Hide initially

            # Set up exit handling
            self.root.protocol("WM_DELETE_WINDOW", self.on_exit)

            print("Showing login window...")
            self.show_login()

            print("Starting main event loop...")
            self.root.mainloop()
            print("Application ended")

        except Exception as e:
            print(f"Application error: {e}")
            import traceback

            traceback.print_exc()

    def show_login(self):
        """Show the login window."""
        try:
            print("Creating login window...")
            self.login_window = SimpleLoginWindow(self.root, self.on_login_success)
            print("Login window created")
        except Exception as e:
            print(f"Failed to create login window: {e}")
            import traceback

            traceback.print_exc()
            self.on_exit()

    def on_login_success(self, encryption_key):
        """Handle successful login."""
        print("Login successful, creating main window...")
        self.encryption_key = encryption_key
        self.create_main_window()

    def create_main_window(self):
        """Create the main application window."""
        try:
            print("Creating main window...")

            # Show main window
            self.root.deiconify()

            # Clear any existing widgets
            for widget in self.root.winfo_children():
                widget.destroy()

            # Create main content
            main_frame = ttk.Frame(self.root, padding="20")
            main_frame.pack(fill=tk.BOTH, expand=True)

            title_label = ttk.Label(
                main_frame,
                text="🖥️ Vault Server Manager (Test Mode)",
                font=("Arial", 16, "bold"),
            )
            title_label.pack(pady=(0, 20))

            info_label = ttk.Label(
                main_frame,
                text="Login successful! This is the main application window.\nIn the full version, this would show your servers.",
            )
            info_label.pack(pady=20)

            # Add some test content
            test_frame = ttk.LabelFrame(main_frame, text="Test Server List", padding=10)
            test_frame.pack(fill=tk.BOTH, expand=True, pady=20)

            ttk.Label(test_frame, text="• Production Server (192.168.1.100)").pack(
                anchor=tk.W, pady=2
            )
            ttk.Label(test_frame, text="• Development Server (192.168.1.101)").pack(
                anchor=tk.W, pady=2
            )
            ttk.Label(test_frame, text="• Testing Server (192.168.1.102)").pack(
                anchor=tk.W, pady=2
            )

            # Add close button
            close_btn = ttk.Button(
                main_frame, text="Close Application", command=self.on_exit
            )
            close_btn.pack(pady=20)

            print("Main window created successfully")

        except Exception as e:
            print(f"Failed to create main window: {e}")
            import traceback

            traceback.print_exc()

    def on_exit(self):
        """Handle application exit."""
        print("Exiting application...")
        if self.root:
            self.root.quit()
        sys.exit(0)


def main():
    """Main entry point."""
    print("=" * 50)
    print("VAULT GUI TEST APPLICATION")
    print("=" * 50)

    app = SimpleMainApp()
    app.run()


if __name__ == "__main__":
    main()
