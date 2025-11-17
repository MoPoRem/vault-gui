"""
Login window for the Vault GUI application.

This module provides the LoginWindow class that handles user authentication
through a GUI login screen with master password validation.
"""

import tkinter as tk
from tkinter import ttk, messagebox
import asyncio
import sys
import os

# Add parent directory to path to import models
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from tortoise import Tortoise
from models import Server
from vaultv2.crypto_utils import derive_key, decrypt
from config import TORTOISE_ORM


class LoginWindow:
    """Login window for master password authentication."""

    def __init__(self, parent=None, callback=None):
        """
        Initialize login dialog.

        Args:
            parent: Parent window (optional)
            callback: Function to call on successful authentication
        """
        self.parent = parent
        self.callback = callback
        self.encryption_key = None

        # Create login window with responsive design
        self.window = tk.Toplevel(parent) if parent else tk.Tk()
        self.window.title("Vault Login")
        self.window.geometry("450x250")
        self.window.minsize(400, 200)
        self.window.resizable(True, False)

        # Configure grid weights for responsive layout
        self.window.columnconfigure(0, weight=1)
        self.window.rowconfigure(0, weight=1)

        # Center the window
        self.center_window()

        # Make window modal
        if parent:
            self.window.transient(parent)
            self.window.grab_set()

        # Ensure window is visible and stays on top initially
        self.window.lift()
        self.window.attributes("-topmost", True)
        self.window.after(1000, lambda: self.window.attributes("-topmost", False))

        # Handle window closing
        self.window.protocol("WM_DELETE_WINDOW", self.on_cancel_click)

        # Configure styling
        self._configure_login_styles()

        # Create GUI elements
        self.create_widgets()

        # Set up accessibility and keyboard shortcuts
        self._setup_login_accessibility()

        # Focus on password field
        self.password_entry.focus_set()

    def center_window(self):
        """Center the login window on screen with responsive positioning."""
        self.window.update_idletasks()
        width = self.window.winfo_reqwidth()
        height = self.window.winfo_reqheight()

        # Get screen dimensions
        screen_width = self.window.winfo_screenwidth()
        screen_height = self.window.winfo_screenheight()

        # Calculate center position
        x = (screen_width // 2) - (width // 2)
        y = (screen_height // 2) - (height // 2)

        # Ensure window stays on screen
        x = max(0, min(x, screen_width - width))
        y = max(0, min(y, screen_height - height))

        self.window.geometry(f"{width}x{height}+{x}+{y}")

    def _configure_login_styles(self):
        """Configure styles for the login window."""
        try:
            style = ttk.Style()

            # Configure login-specific styles
            style.configure("Login.TLabel", font=("Arial", 10))
            style.configure("LoginTitle.TLabel", font=("Arial", 16, "bold"))
            style.configure("LoginError.TLabel", font=("Arial", 9), foreground="red")
            style.configure("Login.TButton", padding=(10, 5))

        except Exception as e:
            print(f"Warning: Could not configure login styles: {e}")

    def _setup_login_accessibility(self):
        """Set up accessibility features for the login window."""
        # Keyboard shortcuts
        self.window.bind("<Return>", lambda e: self.on_login_click())
        self.window.bind("<Escape>", lambda e: self.on_cancel_click())

        # Focus management
        self.window.bind("<Tab>", self._cycle_login_focus)
        self.window.bind(
            "<Shift-Tab>", lambda e: self._cycle_login_focus(e, reverse=True)
        )

    def _cycle_login_focus(self, event, reverse=False):
        """Cycle focus between login form elements."""
        try:
            focusable = [self.password_entry, self.login_button, self.cancel_button]
            current_focus = self.window.focus_get()

            if current_focus in focusable:
                current_index = focusable.index(current_focus)
                if reverse:
                    next_index = (current_index - 1) % len(focusable)
                else:
                    next_index = (current_index + 1) % len(focusable)
                focusable[next_index].focus_set()
            else:
                self.password_entry.focus_set()

            return "break"  # Prevent default tab behavior
        except Exception as e:
            print(f"Login focus cycle error: {e}")

    def create_widgets(self):
        """Create and layout GUI widgets with responsive design."""
        # Main frame with responsive grid
        main_frame = ttk.Frame(self.window, padding="25")
        main_frame.grid(row=0, column=0, sticky="nsew")

        # Configure grid weights for responsive layout
        main_frame.columnconfigure(1, weight=1)
        main_frame.rowconfigure(4, weight=1)  # Allow vertical expansion

        # Application icon/logo area (placeholder)
        icon_frame = ttk.Frame(main_frame)
        icon_frame.grid(row=0, column=0, columnspan=2, pady=(0, 15))

        # Title label with improved styling
        title_label = ttk.Label(
            icon_frame, text="🔐 Vault Login", style="LoginTitle.TLabel"
        )
        title_label.pack()

        # Subtitle
        subtitle_label = ttk.Label(
            icon_frame,
            text="Enter your master password to access stored credentials",
            style="Login.TLabel",
        )
        subtitle_label.pack(pady=(5, 0))

        # Password input section
        input_frame = ttk.LabelFrame(main_frame, text="Authentication", padding="15")
        input_frame.grid(row=1, column=0, columnspan=2, sticky="ew", pady=(0, 15))
        input_frame.columnconfigure(1, weight=1)

        # Password label
        password_label = ttk.Label(
            input_frame, text="Master Password:", style="Login.TLabel"
        )
        password_label.grid(row=0, column=0, sticky="w", pady=(0, 10), padx=(0, 10))

        # Password entry with show/hide functionality
        password_frame = ttk.Frame(input_frame)
        password_frame.grid(row=0, column=1, sticky="ew", pady=(0, 10))
        password_frame.columnconfigure(0, weight=1)

        self.password_var = tk.StringVar()
        self.password_entry = ttk.Entry(
            password_frame,
            textvariable=self.password_var,
            show="*",
            font=("Arial", 11),
            width=25,
        )
        self.password_entry.grid(row=0, column=0, sticky="ew", padx=(0, 5))

        # Show/hide password toggle
        self.show_password_var = tk.BooleanVar()
        show_password_cb = ttk.Checkbutton(
            password_frame,
            text="Show",
            variable=self.show_password_var,
            command=self._toggle_password_visibility,
        )
        show_password_cb.grid(row=0, column=1)

        # Progress indicator (initially hidden)
        self.progress_frame = ttk.Frame(main_frame)
        self.progress_frame.grid(
            row=2, column=0, columnspan=2, sticky="ew", pady=(0, 10)
        )
        self.progress_frame.columnconfigure(0, weight=1)

        self.progress_label = ttk.Label(
            self.progress_frame, text="", style="Login.TLabel"
        )
        self.progress_label.grid(row=0, column=0, pady=(0, 5))

        self.progress_bar = ttk.Progressbar(self.progress_frame, mode="indeterminate")
        self.progress_bar.grid(row=1, column=0, sticky="ew")

        # Initially hide progress
        self.progress_frame.grid_remove()

        # Error message label with better styling
        self.error_label = ttk.Label(
            main_frame, text="", style="LoginError.TLabel", wraplength=350
        )
        self.error_label.grid(row=3, column=0, columnspan=2, pady=(0, 15))

        # Button frame with improved layout
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=4, column=0, columnspan=2, sticky="ew")
        button_frame.columnconfigure(0, weight=1)

        # Button container for centering
        button_container = ttk.Frame(button_frame)
        button_container.pack(expand=True)

        # Login button with improved styling
        self.login_button = ttk.Button(
            button_container,
            text="Login",
            command=self.on_login_click,
            style="Login.TButton",
            width=12,
        )
        self.login_button.pack(side=tk.LEFT, padx=(0, 10))

        # Cancel button
        self.cancel_button = ttk.Button(
            button_container,
            text="Cancel",
            command=self.on_cancel_click,
            style="Login.TButton",
            width=12,
        )
        self.cancel_button.pack(side=tk.LEFT)

    def _toggle_password_visibility(self):
        """Toggle password field visibility."""
        if self.show_password_var.get():
            self.password_entry.config(show="")
        else:
            self.password_entry.config(show="*")

    def _show_progress(self, message="Validating..."):
        """Show progress indicator during login validation."""
        self.progress_label.config(text=message)
        self.progress_frame.grid()
        self.progress_bar.start(10)
        self.window.update_idletasks()

    def _hide_progress(self):
        """Hide progress indicator."""
        self.progress_bar.stop()
        self.progress_frame.grid_remove()
        self.window.update_idletasks()

    async def validate_password(self, password: str) -> bool:
        """
        Check master password against derived key by attempting to decrypt existing data.

        Args:
            password: Master password to validate

        Returns:
            True if password is valid, False otherwise
        """
        try:
            # Derive encryption key from password
            key = derive_key(password)

            # Initialize database connection
            await Tortoise.init(config=TORTOISE_ORM)

            # Try to get any server to test decryption
            servers = await Server.all().limit(1)

            if servers:
                # Try to decrypt a field from the first server
                test_server = servers[0]
                try:
                    # Attempt to decrypt username field
                    decrypt(test_server.username, key)
                    self.encryption_key = key
                    return True
                except Exception:
                    # Decryption failed, wrong password
                    return False
            else:
                # No servers exist yet, password is valid by default
                # (This handles the case of first-time setup)
                self.encryption_key = key
                return True

        except Exception as e:
            print(f"Error validating password: {e}")
            return False
        finally:
            # Close database connection
            try:
                await Tortoise.close_connections()
            except:
                pass

    def on_login_click(self):
        """Process login attempt with enhanced feedback."""
        password = self.password_var.get().strip()

        if not password:
            self.show_error("Please enter your master password.")
            self.password_entry.focus_set()
            return

        # Clear any previous error messages
        self.show_error("")

        # Disable login button and show progress
        self.login_button.config(state="disabled")
        self.cancel_button.config(state="disabled")
        self._show_progress("Validating master password...")

        # Run password validation in async context
        try:
            # Create new event loop for this thread if needed
            try:
                loop = asyncio.get_event_loop()
            except RuntimeError:
                loop = asyncio.new_event_loop()
                asyncio.set_event_loop(loop)

            # Validate password
            is_valid = loop.run_until_complete(self.validate_password(password))

            if is_valid:
                # Password is correct
                self._show_progress("Authentication successful...")
                self.window.after(500, self._complete_login)  # Brief success message
            else:
                # Password is incorrect
                self._hide_progress()
                self.show_error(
                    "Invalid master password. Please check your password and try again."
                )
                self.password_var.set("")  # Clear password field
                self.password_entry.focus_set()

        except Exception as e:
            self._hide_progress()
            self.show_error(f"Authentication error: {str(e)}")
            print(f"Login error details: {e}")  # Debug logging

        finally:
            # Re-enable buttons (only if window still exists)
            try:
                if not hasattr(self, "_login_successful"):
                    self.login_button.config(state="normal")
                    self.cancel_button.config(state="normal")
            except tk.TclError:
                # Window was destroyed, ignore the error
                pass

    def _complete_login(self):
        """Complete the login process after successful validation."""
        try:
            self._login_successful = True
            if self.callback:
                self.callback(self.encryption_key)
            self.window.destroy()
        except Exception as e:
            self._hide_progress()
            self.show_error(f"Login completion error: {str(e)}")
            self.login_button.config(state="normal")
            self.cancel_button.config(state="normal")

    def on_cancel_click(self):
        """Exit application when cancel is clicked or window is closed."""
        if self.parent:
            # If there's a parent window, exit the entire application
            self.parent.quit()
            sys.exit(0)
        else:
            # If this is the main window, exit the application
            self.window.quit()
            sys.exit(0)

    def show_error(self, message: str):
        """
        Display error message to user.

        Args:
            message: Error message to display
        """
        self.error_label.config(text=message)

        # Clear error message after 5 seconds
        self.window.after(5000, lambda: self.error_label.config(text=""))

    def show(self):
        """Show the login window and wait for user interaction."""
        if not self.parent:
            self.window.mainloop()
