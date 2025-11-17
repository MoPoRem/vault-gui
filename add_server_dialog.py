"""
Add/Edit server dialog for credential management.

This module provides the AddServerDialog class that presents a form
for adding new servers or editing existing server credentials.
"""

import tkinter as tk
from tkinter import ttk, messagebox
import asyncio


class AddServerDialog:
    """Form dialog for adding/editing server credentials."""

    def __init__(self, parent, server_manager, server_id=None):
        """
        Initialize the add/edit server dialog.

        Args:
            parent: Parent window
            server_manager: ServerManager instance
            server_id: Optional server ID for editing existing server
        """
        self.parent = parent
        self.server_manager = server_manager
        self.server_id = server_id
        self.dialog = None
        self.result = None

        # Form variables
        self.name_var = tk.StringVar()
        self.username_var = tk.StringVar()
        self.host_var = tk.StringVar()
        self.port_var = tk.StringVar(value="22")  # Default SSH port
        self.password_var = tk.StringVar()
        self.show_password_var = tk.BooleanVar()

        # Create and show dialog
        self.create_dialog()
        if self.server_id:
            self.load_server_data(self.server_id)

    def create_dialog(self):
        """Create the dialog window and form elements with responsive design."""
        # Create modal dialog with responsive sizing
        self.dialog = tk.Toplevel(self.parent)
        self.dialog.title("Add Server" if not self.server_id else "Edit Server")
        self.dialog.geometry("550x500")
        self.dialog.minsize(500, 450)
        self.dialog.resizable(True, True)
        self.dialog.transient(self.parent)
        self.dialog.grab_set()

        # Configure grid weights for responsive layout
        self.dialog.columnconfigure(0, weight=1)
        self.dialog.rowconfigure(0, weight=1)

        # Center the dialog
        self._center_dialog()

        # Dialog styling will use default ttk styles

        # Create main frame with responsive grid
        main_frame = ttk.Frame(self.dialog, padding="25")
        main_frame.grid(row=0, column=0, sticky="nsew")

        # Configure main frame grid weights
        main_frame.columnconfigure(0, weight=1)
        main_frame.rowconfigure(1, weight=1)  # Form area gets most space

        # Title section
        title_frame = ttk.Frame(main_frame)
        title_frame.grid(row=0, column=0, sticky="ew", pady=(0, 20))

        title_label = ttk.Label(
            title_frame,
            text="🖥️ Add New Server" if not self.server_id else "🖥️ Edit Server",
            font=("Arial", 16, "bold"),
        )
        title_label.pack()

        subtitle_text = (
            "Enter server connection details"
            if not self.server_id
            else "Update server connection details"
        )
        subtitle_label = ttk.Label(title_frame, text=subtitle_text, font=("Arial", 10))
        subtitle_label.pack(pady=(5, 0))

        # Form fields
        self.create_form_fields(main_frame)

        # Buttons
        self.create_buttons(main_frame)

        # Bind events and set up accessibility
        self._setup_dialog_events()

        # Focus on first field
        self.name_entry.focus()

    def _center_dialog(self):
        """Center the dialog on the parent window or screen."""
        self.dialog.update_idletasks()
        width = self.dialog.winfo_reqwidth()
        height = self.dialog.winfo_reqheight()

        if self.parent:
            # Center on parent window
            parent_x = self.parent.winfo_x()
            parent_y = self.parent.winfo_y()
            parent_width = self.parent.winfo_width()
            parent_height = self.parent.winfo_height()

            x = parent_x + (parent_width // 2) - (width // 2)
            y = parent_y + (parent_height // 2) - (height // 2)
        else:
            # Center on screen
            screen_width = self.dialog.winfo_screenwidth()
            screen_height = self.dialog.winfo_screenheight()
            x = (screen_width // 2) - (width // 2)
            y = (screen_height // 2) - (height // 2)

        # Ensure dialog stays on screen
        x = max(0, min(x, self.dialog.winfo_screenwidth() - width))
        y = max(0, min(y, self.dialog.winfo_screenheight() - height))

        self.dialog.geometry(f"{width}x{height}+{x}+{y}")

    def _setup_dialog_events(self):
        """Set up dialog events and accessibility features."""
        # Window events
        self.dialog.protocol("WM_DELETE_WINDOW", self.on_cancel)

        # Keyboard shortcuts
        self.dialog.bind("<Control-Return>", lambda e: self.on_save())
        self.dialog.bind("<Escape>", lambda e: self.on_cancel())
        self.dialog.bind("<Control-s>", lambda e: self.on_save())

        # Focus management
        self.dialog.bind("<Tab>", self._cycle_dialog_focus)
        self.dialog.bind(
            "<Shift-Tab>", lambda e: self._cycle_dialog_focus(e, reverse=True)
        )

    def _cycle_dialog_focus(self, event, reverse=False):
        """Cycle focus between dialog form elements."""
        try:
            focusable = [
                self.name_entry,
                self.username_entry,
                self.host_entry,
                self.port_entry,
                self.password_entry,
                self.save_btn,
                self.cancel_btn,
            ]

            current_focus = self.dialog.focus_get()

            if current_focus in focusable:
                current_index = focusable.index(current_focus)
                if reverse:
                    next_index = (current_index - 1) % len(focusable)
                else:
                    next_index = (current_index + 1) % len(focusable)
                focusable[next_index].focus_set()
            else:
                self.name_entry.focus_set()

            return "break"  # Prevent default tab behavior
        except Exception as e:
            print(f"Dialog focus cycle error: {e}")

    def create_form_fields(self, parent):
        """Create form input fields with responsive layout."""
        # Form container with better styling
        form_container = ttk.LabelFrame(parent, text="Server Details", padding=15)
        form_container.grid(row=1, column=0, sticky="nsew", pady=(0, 20))

        # Configure form grid weights
        form_container.columnconfigure(1, weight=1)

        # Name field with validation indicator
        name_frame = ttk.Frame(form_container)
        name_frame.grid(row=0, column=0, columnspan=2, sticky="ew", pady=(0, 10))
        name_frame.columnconfigure(1, weight=1)

        ttk.Label(name_frame, text="Server Name:", font=("Arial", 10, "bold")).grid(
            row=0, column=0, sticky="w", padx=(0, 10)
        )
        self.name_entry = ttk.Entry(
            name_frame, textvariable=self.name_var, font=("Arial", 10), width=30
        )
        self.name_entry.grid(row=0, column=1, sticky="ew")

        # Name validation indicator
        self.name_indicator = ttk.Label(name_frame, text="", foreground="red")
        self.name_indicator.grid(row=1, column=1, sticky="w", pady=(2, 0))

        # Connection details section
        conn_frame = ttk.LabelFrame(
            form_container, text="Connection Details", padding=10
        )
        conn_frame.grid(row=1, column=0, columnspan=2, sticky="ew", pady=(0, 10))
        conn_frame.columnconfigure(1, weight=1)

        # Username field
        ttk.Label(conn_frame, text="Username:").grid(
            row=0, column=0, sticky="w", pady=(0, 8), padx=(0, 10)
        )
        self.username_entry = ttk.Entry(
            conn_frame, textvariable=self.username_var, font=("Arial", 10), width=30
        )
        self.username_entry.grid(row=0, column=1, sticky="ew", pady=(0, 8))

        # Host field with validation
        host_frame = ttk.Frame(conn_frame)
        host_frame.grid(row=1, column=0, columnspan=2, sticky="ew", pady=(0, 8))
        host_frame.columnconfigure(1, weight=1)

        ttk.Label(host_frame, text="Host/IP:").grid(
            row=0, column=0, sticky="w", padx=(0, 10)
        )
        self.host_entry = ttk.Entry(
            host_frame, textvariable=self.host_var, font=("Arial", 10), width=30
        )
        self.host_entry.grid(row=0, column=1, sticky="ew")

        # Host validation indicator
        self.host_indicator = ttk.Label(host_frame, text="", foreground="red")
        self.host_indicator.grid(row=1, column=1, sticky="w", pady=(2, 0))

        # Port field with validation
        port_frame = ttk.Frame(conn_frame)
        port_frame.grid(row=2, column=0, columnspan=2, sticky="ew", pady=(0, 8))
        port_frame.columnconfigure(1, weight=1)

        ttk.Label(port_frame, text="Port:").grid(
            row=0, column=0, sticky="w", padx=(0, 10)
        )
        self.port_entry = ttk.Entry(
            port_frame, textvariable=self.port_var, font=("Arial", 10), width=30
        )
        self.port_entry.grid(row=0, column=1, sticky="ew")

        # Port validation indicator
        self.port_indicator = ttk.Label(port_frame, text="", foreground="red")
        self.port_indicator.grid(row=1, column=1, sticky="w", pady=(2, 0))

        # Password section
        pass_frame = ttk.LabelFrame(form_container, text="Authentication", padding=10)
        pass_frame.grid(row=2, column=0, columnspan=2, sticky="ew", pady=(0, 10))
        pass_frame.columnconfigure(0, weight=1)

        # Password field with show/hide functionality
        password_input_frame = ttk.Frame(pass_frame)
        password_input_frame.grid(row=0, column=0, sticky="ew")
        password_input_frame.columnconfigure(0, weight=1)

        self.password_entry = ttk.Entry(
            password_input_frame,
            textvariable=self.password_var,
            show="*",
            font=("Arial", 10),
            width=25,
        )
        self.password_entry.grid(row=0, column=0, sticky="ew", padx=(0, 10))

        # Show/hide password checkbox
        show_password_cb = ttk.Checkbutton(
            password_input_frame,
            text="Show Password",
            variable=self.show_password_var,
            command=self.toggle_password_visibility,
        )
        show_password_cb.grid(row=0, column=1)

        # Password strength indicator
        self.password_strength = ttk.Label(pass_frame, text="", font=("Arial", 9))
        self.password_strength.grid(row=1, column=0, sticky="w", pady=(5, 0))

        # Real-time validation setup
        self._setup_validation()

        # Overall validation message area
        self.validation_frame = ttk.Frame(form_container)
        self.validation_frame.grid(
            row=3, column=0, columnspan=2, sticky="ew", pady=(10, 0)
        )

        self.validation_label = ttk.Label(
            self.validation_frame,
            text="",
            foreground="red",
            font=("Arial", 9),
            wraplength=400,
        )
        self.validation_label.pack()

    def _setup_validation(self):
        """Set up real-time form validation."""
        # Bind validation events
        self.name_var.trace_add("write", self._validate_name)
        self.host_var.trace_add("write", self._validate_host)
        self.port_var.trace_add("write", self._validate_port)
        self.password_var.trace_add("write", self._validate_password)

    def _validate_name(self, *args):
        """Validate server name field."""
        name = self.name_var.get().strip()
        if not name:
            self.name_indicator.config(text="Required", foreground="red")
        elif len(name) < 2:
            self.name_indicator.config(text="Too short", foreground="orange")
        else:
            self.name_indicator.config(text="✓", foreground="green")

    def _validate_host(self, *args):
        """Validate host field."""
        host = self.host_var.get().strip()
        if not host:
            self.host_indicator.config(text="Required", foreground="red")
        else:
            self.host_indicator.config(text="✓", foreground="green")

    def _validate_port(self, *args):
        """Validate port field."""
        port = self.port_var.get().strip()
        if not port:
            self.port_indicator.config(text="Required", foreground="red")
        else:
            try:
                port_num = int(port)
                if 1 <= port_num <= 65535:
                    self.port_indicator.config(text="✓", foreground="green")
                else:
                    self.port_indicator.config(text="Invalid range", foreground="red")
            except ValueError:
                self.port_indicator.config(text="Must be number", foreground="red")

    def _validate_password(self, *args):
        """Validate password and show strength."""
        password = self.password_var.get()
        if not password:
            self.password_strength.config(text="Password required", foreground="red")
        elif len(password) < 6:
            self.password_strength.config(text="Weak password", foreground="orange")
        elif len(password) < 12:
            self.password_strength.config(text="Good password", foreground="blue")
        else:
            self.password_strength.config(text="Strong password", foreground="green")

    def create_buttons(self, parent):
        """Create dialog buttons with improved styling and layout."""
        button_frame = ttk.Frame(parent)
        button_frame.grid(row=2, column=0, sticky="ew", pady=(10, 0))
        button_frame.columnconfigure(0, weight=1)

        # Button container for centering
        button_container = ttk.Frame(button_frame)
        button_container.pack(expand=True)

        # Save button (primary action)
        self.save_btn = ttk.Button(
            button_container,
            text="💾 Save Server" if not self.server_id else "💾 Update Server",
            command=self.on_save,
            width=15,
        )
        self.save_btn.pack(side=tk.LEFT, padx=(0, 10))

        # Cancel button
        self.cancel_btn = ttk.Button(
            button_container,
            text="Cancel",
            command=self.on_cancel,
            width=12,
        )
        self.cancel_btn.pack(side=tk.LEFT)

        # Add tooltips
        self._add_button_tooltip(
            self.save_btn, "Save server details (Ctrl+S or Ctrl+Enter)"
        )
        self._add_button_tooltip(self.cancel_btn, "Cancel without saving (Escape)")

    def _add_button_tooltip(self, widget, text):
        """Add tooltip to button."""

        def on_enter(event):
            tooltip = tk.Toplevel()
            tooltip.wm_overrideredirect(True)
            tooltip.wm_geometry(f"+{event.x_root+10}+{event.y_root+10}")

            label = ttk.Label(
                tooltip,
                text=text,
                background="lightyellow",
                relief="solid",
                borderwidth=1,
                font=("Arial", 9),
            )
            label.pack()

            widget.tooltip = tooltip

        def on_leave(event):
            if hasattr(widget, "tooltip"):
                widget.tooltip.destroy()
                del widget.tooltip

        widget.bind("<Enter>", on_enter)
        widget.bind("<Leave>", on_leave)

    def toggle_password_visibility(self):
        """Toggle password field visibility."""
        if self.show_password_var.get():
            self.password_entry.config(show="")
        else:
            self.password_entry.config(show="*")

    def validate_form(self):
        """
        Check required fields and format with enhanced validation.

        Returns:
            True if form is valid, False otherwise
        """
        errors = []
        warnings = []

        # Check required fields with specific guidance
        name = self.name_var.get().strip()
        if not name:
            errors.append("• Server name is required")
        elif len(name) < 2:
            errors.append("• Server name must be at least 2 characters")
        elif len(name) > 50:
            errors.append("• Server name must be less than 50 characters")

        username = self.username_var.get().strip()
        if not username:
            errors.append("• Username is required")
        elif len(username) > 32:
            warnings.append("• Username is unusually long (>32 characters)")

        host = self.host_var.get().strip()
        if not host:
            errors.append("• Host/IP address is required")
        elif len(host) > 253:
            errors.append("• Host/IP address is too long")
        else:
            # Basic host validation
            if not self._is_valid_host(host):
                warnings.append(
                    "• Host format may be invalid (should be IP or domain name)"
                )

        port_str = self.port_var.get().strip()
        if not port_str:
            errors.append("• Port number is required")
        else:
            try:
                port = int(port_str)
                if port < 1 or port > 65535:
                    errors.append("• Port must be between 1 and 65535")
                elif port < 1024 and port != 22:
                    warnings.append(
                        f"• Port {port} is a system port (usually requires admin privileges)"
                    )
            except ValueError:
                errors.append("• Port must be a valid number")

        password = self.password_var.get()
        if not password:
            errors.append("• Password is required")
        elif len(password) < 4:
            warnings.append(
                "• Password is very short (consider using a stronger password)"
            )
        elif len(password) > 128:
            warnings.append("• Password is unusually long (>128 characters)")

        # Validate server name uniqueness
        if name and not errors:
            try:
                loop = asyncio.new_event_loop()
                asyncio.set_event_loop(loop)
                try:
                    existing_server = loop.run_until_complete(
                        self.server_manager.get_server_by_name(name)
                    )
                    if existing_server and (
                        not self.server_id or existing_server.id != self.server_id
                    ):
                        errors.append(f"• A server named '{name}' already exists")
                finally:
                    loop.close()
            except Exception as e:
                warnings.append("• Could not verify server name uniqueness")
                print(f"Name validation error: {e}")

        # Display validation results
        all_messages = []
        if errors:
            all_messages.append("❌ Errors:")
            all_messages.extend(errors)
        if warnings:
            if errors:
                all_messages.append("")
            all_messages.append("⚠️ Warnings:")
            all_messages.extend(warnings)

        if all_messages:
            self.validation_label.config(
                text="\n".join(all_messages), foreground="red" if errors else "orange"
            )
            return False
        else:
            self.validation_label.config(
                text="✅ All fields are valid", foreground="green"
            )
            return True

    def _is_valid_host(self, host):
        """
        Basic host validation (IP address or domain name).

        Args:
            host: Host string to validate

        Returns:
            True if host appears valid, False otherwise
        """
        import re

        # IPv4 pattern
        ipv4_pattern = r"^(\d{1,3}\.){3}\d{1,3}$"
        if re.match(ipv4_pattern, host):
            # Check if octets are valid
            octets = host.split(".")
            return all(0 <= int(octet) <= 255 for octet in octets)

        # Domain name pattern (basic)
        domain_pattern = r"^[a-zA-Z0-9]([a-zA-Z0-9\-]{0,61}[a-zA-Z0-9])?(\.[a-zA-Z0-9]([a-zA-Z0-9\-]{0,61}[a-zA-Z0-9])?)*$"
        if re.match(domain_pattern, host):
            return True

        # Allow localhost and simple hostnames
        if host.lower() in ["localhost", "127.0.0.1", "::1"]:
            return True

        return False

    def save_server(self):
        """Process form data and save to database with enhanced error handling."""
        if not self.validate_form():
            self._show_validation_help()
            return

        # Disable save button during operation
        self.save_btn.config(state="disabled", text="Saving...")
        self.cancel_btn.config(state="disabled")

        try:
            # Prepare server data
            server_data = {
                "name": self.name_var.get().strip(),
                "username": self.username_var.get().strip(),
                "host": self.host_var.get().strip(),
                "port": self.port_var.get().strip(),
                "password": self.password_var.get(),  # Don't strip password
            }

            # Show progress feedback
            operation = "Updating" if self.server_id else "Adding"
            self.validation_label.config(
                text=f"💾 {operation} server '{server_data['name']}'...",
                foreground="blue",
            )
            self.dialog.update_idletasks()

            # Save server (async operation)
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            try:
                if self.server_id:
                    # Update existing server
                    success = loop.run_until_complete(
                        self.server_manager.update_server(self.server_id, server_data)
                    )
                else:
                    # Add new server
                    success = loop.run_until_complete(
                        self.server_manager.add_server(server_data)
                    )

                if success:
                    self.validation_label.config(
                        text=f"✅ Server '{server_data['name']}' saved successfully!",
                        foreground="green",
                    )
                    self.result = "saved"
                    # Brief delay to show success message
                    self.dialog.after(1000, self.dialog.destroy)
                else:
                    self._show_save_error("Failed to save server to database.")

            finally:
                loop.close()

        except asyncio.TimeoutError:
            self._show_save_error("Save operation timed out. Please try again.")
        except Exception as e:
            error_msg = str(e)
            if "unique" in error_msg.lower() or "duplicate" in error_msg.lower():
                self._show_save_error(
                    f"A server with the name '{server_data['name']}' already exists. "
                    f"Please choose a different name."
                )
            elif "connection" in error_msg.lower():
                self._show_save_error(
                    "Database connection error. Please check if the application "
                    "has proper database access and try again."
                )
            elif "permission" in error_msg.lower():
                self._show_save_error(
                    "Permission denied. Please check if the application has "
                    "write access to the database file."
                )
            else:
                self._show_save_error(f"Unexpected error: {error_msg}")

            print(f"Save server error: {e}")  # Debug logging

        finally:
            # Re-enable buttons
            try:
                self.save_btn.config(
                    state="normal",
                    text="💾 Save Server" if not self.server_id else "💾 Update Server",
                )
                self.cancel_btn.config(state="normal")
            except tk.TclError:
                pass  # Dialog was destroyed

    def _show_save_error(self, message):
        """Show save error with consistent formatting."""
        self.validation_label.config(text=f"❌ {message}", foreground="red")
        self.result = "error"
        messagebox.showerror("Save Error", message, parent=self.dialog)

    def _show_validation_help(self):
        """Show help for validation errors."""
        help_msg = (
            "Please fix the validation errors above before saving.\n\n"
            "💡 Tips:\n"
            "• Server name should be unique and descriptive\n"
            "• Host can be an IP address or domain name\n"
            "• Port should be a number between 1-65535 (22 is default for SSH)\n"
            "• All fields are required for proper server connection"
        )
        messagebox.showinfo("Validation Help", help_msg, parent=self.dialog)

    def load_server_data(self, server_id):
        """
        Load existing server for editing.

        Args:
            server_id: ID of server to load
        """
        try:
            # Load server data (async operation)
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            try:
                server_details = loop.run_until_complete(
                    self.server_manager.get_server_details(server_id)
                )

                if server_details:
                    self.name_var.set(server_details.get("name", ""))
                    self.username_var.set(server_details.get("username", ""))
                    self.host_var.set(server_details.get("host", ""))
                    self.port_var.set(server_details.get("port", "22"))
                    self.password_var.set(server_details.get("password", ""))
                else:
                    messagebox.showerror(
                        "Error", "Server not found", parent=self.dialog
                    )
                    self.result = "error"
                    self.dialog.destroy()
                    return

            finally:
                loop.close()

        except Exception as e:
            messagebox.showerror(
                "Error", f"Failed to load server data: {str(e)}", parent=self.dialog
            )
            self.result = "error"
            self.dialog.destroy()

    def on_save(self):
        """Handle save button click."""
        self.save_server()

    def on_cancel(self):
        """Handle cancel button click or window close."""
        self.result = "cancelled"
        self.dialog.destroy()

    def show(self):
        """
        Show the dialog and wait for result.

        Returns:
            'saved' if server was saved, 'cancelled' if cancelled
        """
        self.dialog.wait_window()
        return self.result
