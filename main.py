"""
Main application entry point for Vault GUI.

This module contains the MainApplication class that manages the overall
application lifecycle, authentication flow, and main window interface.
"""

import tkinter as tk
from tkinter import ttk, messagebox
import sys
import os
import asyncio
import threading
import time
from enum import Enum

# Add parent directory to path to import from root
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# from vaultv2.login_window import LoginWindow  # Not needed - using inline login
from vaultv2.server_manager import ServerManager
from vaultv2.ssh_launcher import SSHLauncher


class FeedbackType(Enum):
    """Types of user feedback messages."""

    SUCCESS = "success"
    ERROR = "error"
    WARNING = "warning"
    INFO = "info"


class MainApplication:
    """Main application controller for the Vault GUI."""

    def __init__(self):
        """Initialize the main application."""
        self.root = None
        self.encryption_key = None
        self.server_manager = None
        self.ssh_launcher = None
        self.is_running = False
        self.loading_indicator = None
        self.progress_var = None

    def run(self):
        """Start the application by checking for password in argv or showing the login window."""
        try:
            # Check if password is provided via command line arguments
            password_from_argv = None
            if len(sys.argv) > 1:
                password_from_argv = sys.argv[1]
                print("Password provided via command line arguments")
            
            self.root = tk.Tk()
            # Don't hide the main window initially - show login in main window

            # Set up proper exit handling
            self.root.protocol("WM_DELETE_WINDOW", self.on_exit)

            # Configure ttk styling for better appearance
            self._configure_styles()

            self.is_running = True
            print("Starting application...")
            
            # If password provided via argv, authenticate directly
            if password_from_argv:
                try:
                    from vaultv2.crypto_utils import derive_key
                    encryption_key = derive_key(password_from_argv)
                    self.on_login_success(encryption_key)
                except Exception as e:
                    print(f"Authentication with argv password failed: {e}")
                    messagebox.showerror(
                        "Authentication Error", 
                        f"Failed to authenticate with provided password: {str(e)}"
                    )
                    sys.exit(1)
            else:
                # Configure root window properties for login
                self.root.title("Vault Login")
                self.root.geometry("450x300")
                self.root.resizable(True, False)

                # Configure window icon and styling
                try:
                    # Set window icon if available
                    self.root.iconname("Vault")
                except:
                    pass

                # Configure grid weights for responsive layout
                self.root.columnconfigure(0, weight=1)
                self.root.rowconfigure(0, weight=1)

                self.show_login()

            print("Starting main event loop...")
            # Start the main event loop
            self.root.mainloop()
            print("Main event loop ended")

        except Exception as e:
            messagebox.showerror(
                "Application Error", f"Failed to start application: {str(e)}"
            )
            sys.exit(1)

    def _configure_styles(self):
        """Configure ttk styles for better appearance and accessibility."""
        try:
            style = ttk.Style()

            # Configure button styles with better focus indicators
            style.configure("Toolbar.TButton", padding=(8, 4))
            style.map(
                "Toolbar.TButton",
                focuscolor=[("focus", "blue")],
                relief=[("pressed", "sunken"), ("!pressed", "raised")],
            )

            # Configure treeview for better readability
            style.configure("Treeview", rowheight=25)
            style.configure("Treeview.Heading", font=("Arial", 10, "bold"))

            # Configure frame styles
            style.configure("Card.TFrame", relief="solid", borderwidth=1)

        except Exception as e:
            print(f"Warning: Could not configure styles: {e}")

    def show_feedback(
        self,
        message,
        feedback_type=FeedbackType.INFO,
        duration=3000,
        show_dialog=False,
        parent=None,
    ):
        """
        Show user feedback with multiple display options.

        Args:
            message: Feedback message to display
            feedback_type: Type of feedback (success, error, warning, info)
            duration: Duration to show message in status bar (ms)
            show_dialog: Whether to show a dialog box
            parent: Parent window for dialog
        """
        try:
            # Update status bar with appropriate styling
            if hasattr(self, "status_var"):
                status_message = f"{feedback_type.value.upper()}: {message}"
                self.status_var.set(status_message)

                # Clear status after duration
                if duration > 0:
                    self.root.after(duration, lambda: self.status_var.set("Ready"))

            # Show dialog if requested
            if show_dialog:
                dialog_parent = parent or self.root
                if feedback_type == FeedbackType.SUCCESS:
                    messagebox.showinfo("Success", message, parent=dialog_parent)
                elif feedback_type == FeedbackType.ERROR:
                    messagebox.showerror("Error", message, parent=dialog_parent)
                elif feedback_type == FeedbackType.WARNING:
                    messagebox.showwarning("Warning", message, parent=dialog_parent)
                else:
                    messagebox.showinfo("Information", message, parent=dialog_parent)

            # Log message for debugging
            print(f"[{feedback_type.value.upper()}] {message}")

        except Exception as e:
            print(f"Error showing feedback: {e}")
            # Fallback to basic status update
            try:
                if hasattr(self, "status_var"):
                    self.status_var.set(message)
            except:
                pass

    def show_success(self, message, show_dialog=False, duration=3000):
        """Show success feedback."""
        self.show_feedback(message, FeedbackType.SUCCESS, duration, show_dialog)

    def show_error(self, message, show_dialog=True, duration=5000):
        """Show error feedback."""
        self.show_feedback(message, FeedbackType.ERROR, duration, show_dialog)

    def show_warning(self, message, show_dialog=False, duration=4000):
        """Show warning feedback."""
        self.show_feedback(message, FeedbackType.WARNING, duration, show_dialog)

    def show_info(self, message, show_dialog=False, duration=3000):
        """Show info feedback."""
        self.show_feedback(message, FeedbackType.INFO, duration, show_dialog)

    def handle_operation_error(self, operation_name, error, show_details=False):
        """
        Handle operation errors with consistent messaging.

        Args:
            operation_name: Name of the operation that failed
            error: Exception or error message
            show_details: Whether to show technical details
        """
        try:
            error_msg = str(error)

            # Create user-friendly error message
            if "connection" in error_msg.lower():
                user_message = f"Connection error during {operation_name}. Please check your network connection."
            elif "permission" in error_msg.lower() or "access" in error_msg.lower():
                user_message = f"Permission denied during {operation_name}. Please check your credentials."
            elif "timeout" in error_msg.lower():
                user_message = (
                    f"Operation timed out during {operation_name}. Please try again."
                )
            elif "not found" in error_msg.lower():
                user_message = f"Resource not found during {operation_name}. Please verify the details."
            else:
                user_message = f"An error occurred during {operation_name}."

            # Add technical details if requested
            if show_details:
                user_message += f"\n\nTechnical details: {error_msg}"

            self.show_error(user_message)

            # Log full error for debugging
            print(f"Operation error [{operation_name}]: {error}")

        except Exception as e:
            print(f"Error in error handler: {e}")
            self.show_error(f"An unexpected error occurred during {operation_name}.")

    def confirm_action(self, message, title="Confirm Action", default_no=True):
        """
        Show confirmation dialog with consistent styling.

        Args:
            message: Confirmation message
            title: Dialog title
            default_no: Whether 'No' is the default button

        Returns:
            True if user confirms, False otherwise
        """
        try:
            result = messagebox.askyesno(
                title,
                message,
                parent=self.root,
                default="no" if default_no else "yes",
                icon="question",
            )
            return result
        except Exception as e:
            print(f"Error showing confirmation dialog: {e}")
            return False

    def show_loading(self, message="Loading..."):
        """
        Show loading indicator with progress feedback.

        Args:
            message: Loading message to display
        """
        if not hasattr(self, "loading_frame") or not self.loading_frame:
            # Create loading overlay
            self.loading_frame = tk.Toplevel(self.root)
            self.loading_frame.title("Loading")
            self.loading_frame.geometry("300x120")
            self.loading_frame.resizable(False, False)
            self.loading_frame.transient(self.root)
            self.loading_frame.grab_set()

            # Center loading window
            self.loading_frame.update_idletasks()
            x = (self.root.winfo_x() + self.root.winfo_width() // 2) - 150
            y = (self.root.winfo_y() + self.root.winfo_height() // 2) - 60
            self.loading_frame.geometry(f"300x120+{x}+{y}")

            # Create loading content
            loading_content = ttk.Frame(self.loading_frame, padding="20")
            loading_content.pack(fill=tk.BOTH, expand=True)

            self.loading_label = ttk.Label(
                loading_content, text=message, font=("Arial", 10)
            )
            self.loading_label.pack(pady=(0, 10))

            # Progress bar
            self.progress_var = tk.DoubleVar()
            self.progress_bar = ttk.Progressbar(
                loading_content, variable=self.progress_var, mode="indeterminate"
            )
            self.progress_bar.pack(fill=tk.X, pady=(0, 10))
            self.progress_bar.start(10)

        else:
            self.loading_label.config(text=message)

        self.loading_frame.update()

    def hide_loading(self):
        """Hide loading indicator."""
        if hasattr(self, "loading_frame") and self.loading_frame:
            try:
                self.progress_bar.stop()
                self.loading_frame.destroy()
                self.loading_frame = None
            except:
                pass

    def show_login(self):
        """Display the login interface in the main window."""
        try:
            print("Creating login interface...")
            self.create_login_interface()
            print("Login interface created successfully")
        except Exception as e:
            print(f"Login interface creation failed: {e}")
            messagebox.showerror(
                "Login Error", f"Failed to show login interface: {str(e)}"
            )
            self.on_exit()

    def create_login_interface(self):
        """Create login interface directly in main window."""
        # Clear any existing widgets
        for widget in self.root.winfo_children():
            widget.destroy()

        # Create main frame
        main_frame = ttk.Frame(self.root, padding="25")
        main_frame.pack(fill=tk.BOTH, expand=True)

        # Title
        title_label = ttk.Label(
            main_frame, text="🔐 Vault Login", font=("Arial", 16, "bold")
        )
        title_label.pack(pady=(0, 15))

        # Subtitle
        subtitle_label = ttk.Label(
            main_frame, text="Enter your master password to access stored credentials"
        )
        subtitle_label.pack(pady=(0, 20))

        # Password input section
        input_frame = ttk.LabelFrame(main_frame, text="Authentication", padding="15")
        input_frame.pack(fill=tk.X, pady=(0, 15))

        password_label = ttk.Label(input_frame, text="Master Password:")
        password_label.pack(anchor=tk.W, pady=(0, 5))

        self.password_var = tk.StringVar()
        self.password_entry = ttk.Entry(
            input_frame,
            textvariable=self.password_var,
            show="*",
            font=("Arial", 11),
            width=30,
        )
        self.password_entry.pack(fill=tk.X, pady=(0, 10))
        self.password_entry.focus_set()

        # Bind Enter key
        self.password_entry.bind("<Return>", lambda e: self.handle_login())

        # Error message label
        self.error_label = ttk.Label(
            main_frame, text="", foreground="red", wraplength=350
        )
        self.error_label.pack(pady=(0, 15))

        # Button frame
        button_frame = ttk.Frame(main_frame)
        button_frame.pack()

        # Login button
        self.login_button = ttk.Button(
            button_frame, text="Login", command=self.handle_login
        )
        self.login_button.pack(side=tk.LEFT, padx=(0, 10))

        # Cancel button
        self.cancel_button = ttk.Button(
            button_frame, text="Cancel", command=self.on_exit
        )
        self.cancel_button.pack(side=tk.LEFT)

    def handle_login(self):
        """Handle login attempt."""
        password = self.password_var.get().strip()

        if not password:
            self.error_label.config(text="Please enter your master password.")
            self.password_entry.focus_set()
            return

        # Clear error message
        self.error_label.config(text="")

        # Disable buttons during validation
        self.login_button.config(state="disabled")
        self.cancel_button.config(state="disabled")

        try:
            # For now, simulate successful login with any non-empty password
            # In the full version, this would validate against the database
            print(f"Login attempt with password length: {len(password)}")

            # Simulate key derivation
            from vaultv2.crypto_utils import derive_key

            encryption_key = derive_key(password)

            # Call the success handler
            self.on_login_success(encryption_key)

        except Exception as e:
            print(f"Login validation error: {e}")
            self.error_label.config(text="Authentication error. Please try again.")
            self.password_var.set("")  # Clear password field
            self.password_entry.focus_set()
        finally:
            # Re-enable buttons (only if they still exist)
            try:
                if hasattr(self, "login_button") and self.login_button.winfo_exists():
                    self.login_button.config(state="normal")
                if hasattr(self, "cancel_button") and self.cancel_button.winfo_exists():
                    self.cancel_button.config(state="normal")
            except tk.TclError:
                # Buttons were destroyed, ignore the error
                pass

    def on_login_success(self, encryption_key):
        """
        Handle successful authentication.

        Args:
            encryption_key: Derived encryption key from master password
        """
        try:
            self.encryption_key = encryption_key
            self.server_manager = ServerManager(encryption_key)
            self.ssh_launcher = SSHLauncher()
            self.create_main_window()
        except Exception as e:
            messagebox.showerror(
                "Authentication Error", f"Failed to initialize application: {str(e)}"
            )
            self.on_exit()

    def create_main_window(self):
        """Create and display the main application window."""
        try:
            # Reconfigure window for main application
            self.root.title("Vault - Server Credential Manager")
            self.root.geometry("900x700")
            self.root.minsize(700, 500)
            self.root.resizable(True, True)

            # Clear any existing widgets (login interface)
            for widget in self.root.winfo_children():
                widget.destroy()

            # Configure root window grid weights
            self.root.columnconfigure(0, weight=1)
            self.root.rowconfigure(0, weight=1)  # Main container gets most space
            self.root.rowconfigure(1, weight=0)  # Status bar fixed height

            # Create main menu bar
            self._create_menu_bar()

            # Create main container with responsive grid layout
            main_container = ttk.Frame(self.root)
            main_container.grid(row=0, column=0, sticky="nsew", padx=10, pady=10)

            # Configure main container grid weights
            main_container.columnconfigure(0, weight=1)
            main_container.rowconfigure(1, weight=1)  # Server list area gets most space

            # Create toolbar
            self._create_toolbar(main_container)

            # Create server list frame with better styling
            server_frame = ttk.LabelFrame(
                main_container, text="Server List", padding=10, style="Card.TFrame"
            )
            server_frame.grid(row=1, column=0, sticky="nsew", pady=(10, 0))

            # Configure server frame grid
            server_frame.columnconfigure(0, weight=1)
            server_frame.rowconfigure(0, weight=1)

            # Create server list with Treeview
            self._create_server_list(server_frame)

            # Create status bar
            self._create_status_bar()

            # Set up keyboard shortcuts and accessibility
            self._setup_keyboard_shortcuts()
            self._setup_accessibility()

            # Hide loading indicator
            self.hide_loading()

        except Exception as e:
            self.hide_loading()
            messagebox.showerror(
                "Window Error", f"Failed to create main window: {str(e)}"
            )
            self.on_exit()

    def _create_server_list(self, parent):
        """Create the server list with Treeview widget."""
        # Create frame for treeview and scrollbars with responsive grid
        tree_frame = ttk.Frame(parent)
        tree_frame.grid(row=0, column=0, sticky="nsew")

        # Configure grid weights for responsive layout
        tree_frame.columnconfigure(0, weight=1)
        tree_frame.rowconfigure(0, weight=1)

        # Create Treeview widget with enhanced columns
        columns = ("ID", "Name", "Host", "Username")
        self.server_tree = ttk.Treeview(
            tree_frame, columns=columns, show="headings", selectmode="browse"
        )

        # Define column headings and responsive widths
        self.server_tree.heading("ID", text="ID")
        self.server_tree.heading("Name", text="Server Name")
        self.server_tree.heading("Host", text="Host/IP")
        self.server_tree.heading("Username", text="Username")

        # Configure columns with responsive sizing
        self.server_tree.column("ID", width=60, minwidth=50, stretch=False)
        self.server_tree.column("Name", width=200, minwidth=150, stretch=True)
        self.server_tree.column("Host", width=180, minwidth=120, stretch=True)
        self.server_tree.column("Username", width=150, minwidth=100, stretch=True)

        # Create vertical scrollbar
        v_scrollbar = ttk.Scrollbar(
            tree_frame, orient=tk.VERTICAL, command=self.server_tree.yview
        )
        self.server_tree.configure(yscrollcommand=v_scrollbar.set)

        # Create horizontal scrollbar for responsive design
        h_scrollbar = ttk.Scrollbar(
            tree_frame, orient=tk.HORIZONTAL, command=self.server_tree.xview
        )
        self.server_tree.configure(xscrollcommand=h_scrollbar.set)

        # Grid layout for treeview and scrollbars
        self.server_tree.grid(row=0, column=0, sticky="nsew")
        v_scrollbar.grid(row=0, column=1, sticky="ns")
        h_scrollbar.grid(row=1, column=0, sticky="ew")

        # Bind events for enhanced interaction
        self.server_tree.bind("<<TreeviewSelect>>", self._on_server_select)
        self.server_tree.bind("<Button-3>", self._show_context_menu)
        self.server_tree.bind("<Double-1>", self._on_server_double_click)
        self.server_tree.bind("<Return>", self._on_server_activate)
        self.server_tree.bind("<space>", self._on_server_activate)

        # Initialize selected server tracking
        self.selected_server_id = None

        # Create context menu
        self._create_context_menu()

        # Load servers from database
        self._refresh_server_list()

    def _add_tooltip(self, widget, text):
        """
        Add tooltip to a widget for better accessibility.

        Args:
            widget: Widget to add tooltip to
            text: Tooltip text
        """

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

    def _update_button_states(self, has_selection):
        """
        Update button states based on server selection.

        Args:
            has_selection: True if a server is selected
        """
        state = "normal" if has_selection else "disabled"
        for button in self.action_buttons:
            button.config(state=state)

    def _setup_accessibility(self):
        """Set up accessibility features and focus management."""
        # Configure focus traversal order
        focus_order = [
            self.server_tree,
        ]

        # Add toolbar buttons to focus order
        for child in self.root.winfo_children():
            if isinstance(child, ttk.Frame):
                for grandchild in child.winfo_children():
                    if isinstance(grandchild, ttk.Button):
                        focus_order.append(grandchild)

        # Set up tab order
        for i, widget in enumerate(focus_order):
            if i < len(focus_order) - 1:
                widget.bind(
                    "<Tab>",
                    lambda e, next_widget=focus_order[i + 1]: next_widget.focus_set(),
                )

    def _on_server_double_click(self, event):
        """Handle double-click on server (launch PuTTY by default)."""
        if self.selected_server_id:
            self._launch_putty()

    def _on_server_activate(self, event):
        """Handle server activation via keyboard (Enter/Space)."""
        if self.selected_server_id:
            # Show server details or launch PuTTY
            self._launch_putty()

    def _on_server_select(self, event):
        """Handle server selection in the treeview."""
        selection = self.server_tree.selection()
        if selection:
            item = self.server_tree.item(selection[0])
            self.selected_server_id = item["values"][0] if item["values"] else None
            server_name = item["values"][1] if len(item["values"]) > 1 else "Unknown"
            self.update_status(f"Selected server: {server_name}")
            self._update_button_states(True)
        else:
            self.selected_server_id = None
            self.update_status("Ready")
            self._update_button_states(False)

    def _refresh_server_list(self):
        """Refresh the server list from database with loading feedback."""
        try:
            # Show loading for longer operations
            if hasattr(self, "root") and self.root.winfo_exists():
                self.update_status("Loading servers...")
                self.root.update_idletasks()

            # Clear existing items
            for item in self.server_tree.get_children():
                self.server_tree.delete(item)

            if self.server_manager:
                # Load servers from database
                servers = asyncio.run(self.server_manager.load_servers())

                if servers:
                    for server in servers:
                        # Get decrypted details for display
                        try:
                            server_details = asyncio.run(
                                self.server_manager.get_server_details(server["id"])
                            )
                            # Insert server into treeview with more details
                            self.server_tree.insert(
                                "",
                                tk.END,
                                values=(
                                    server["id"],
                                    server["name"],
                                    server_details.get("host", "N/A"),
                                    server_details.get("username", "N/A"),
                                ),
                            )
                        except Exception as e:
                            # Fallback to basic info if decryption fails
                            self.server_tree.insert(
                                "",
                                tk.END,
                                values=(server["id"], server["name"], "Error", "Error"),
                            )

                    self.update_status(f"Loaded {len(servers)} servers")
                else:
                    self.update_status(
                        "No servers found - Click 'Add Server' to get started"
                    )
            else:
                self.update_status("Server manager not initialized")

            # Clear selection and update button states
            self.selected_server_id = None
            self._update_button_states(False)

        except Exception as e:
            error_msg = f"Failed to load servers: {str(e)}"
            messagebox.showerror("Database Error", error_msg)
            self.update_status("Error loading servers")
            print(f"Server list refresh error: {e}")  # Debug logging

    def get_selected_server_id(self):
        """Get the currently selected server ID."""
        return self.selected_server_id

    def refresh_servers(self):
        """Public method to refresh server list (called by other components)."""
        self._refresh_server_list()

    def _create_menu_bar(self):
        """Create the main menu bar."""
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)

        # File menu
        file_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="File", menu=file_menu)
        file_menu.add_command(label="Add Server", command=self._add_server)
        file_menu.add_separator()
        file_menu.add_command(label="Exit", command=self.on_exit)

        # Edit menu
        edit_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Edit", menu=edit_menu)
        edit_menu.add_command(label="Delete Server", command=self._delete_server)
        edit_menu.add_separator()
        edit_menu.add_command(label="Refresh", command=self.refresh_servers)

        # Copy menu
        copy_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Copy", menu=copy_menu)
        copy_menu.add_command(
            label="Copy Username\tCtrl+U", command=self._copy_username
        )
        copy_menu.add_command(
            label="Copy Password\tCtrl+P", command=self._copy_password
        )
        copy_menu.add_command(label="Copy Host\tCtrl+H", command=self._copy_host)
        copy_menu.add_command(label="Copy Port\tCtrl+O", command=self._copy_port)

        # SSH menu
        ssh_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="SSH", menu=ssh_menu)
        ssh_menu.add_command(label="Launch SSH", command=self._launch_ssh)
        ssh_menu.add_command(label="Launch PuTTY", command=self._launch_putty)
        ssh_menu.add_command(
            label="Launch PuTTY Session", command=self._launch_putty_session
        )

        # Help menu
        help_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Help", menu=help_menu)
        help_menu.add_command(label="About", command=self._show_about)

    def _create_toolbar(self, parent):
        """Create the toolbar with action buttons and responsive layout."""
        toolbar = ttk.Frame(parent)
        toolbar.grid(row=0, column=0, sticky="ew", pady=(0, 10))

        # Configure toolbar for responsive layout
        toolbar.columnconfigure(0, weight=1)

        # First row - Management and SSH buttons
        first_row = ttk.Frame(toolbar)
        first_row.pack(fill=tk.X, pady=(0, 5))

        # Create button groups for better organization
        # Management buttons group
        mgmt_frame = ttk.Frame(first_row)
        mgmt_frame.pack(side=tk.LEFT, padx=(0, 10))

        # Add Server button with keyboard shortcut indicator
        add_btn = ttk.Button(
            mgmt_frame,
            text="Add Server (Ctrl+N)",
            command=self._add_server,
            style="Toolbar.TButton",
        )
        add_btn.pack(side=tk.LEFT, padx=(0, 5))
        self._add_tooltip(add_btn, "Add a new server (Ctrl+N)")

        # Delete Server button
        self.delete_btn = ttk.Button(
            mgmt_frame,
            text="Delete (Del)",
            command=self._delete_server,
            style="Toolbar.TButton",
        )
        self.delete_btn.pack(side=tk.LEFT, padx=(0, 5))
        self._add_tooltip(self.delete_btn, "Delete selected server (Delete key)")

        # Refresh button
        refresh_btn = ttk.Button(
            mgmt_frame,
            text="Refresh (F5)",
            command=self.refresh_servers,
            style="Toolbar.TButton",
        )
        refresh_btn.pack(side=tk.LEFT, padx=(0, 5))
        self._add_tooltip(refresh_btn, "Refresh server list (F5)")

        # Separator
        ttk.Separator(first_row, orient=tk.VERTICAL).pack(
            side=tk.LEFT, fill=tk.Y, padx=10
        )

        # SSH launch buttons group
        ssh_frame = ttk.Frame(first_row)
        ssh_frame.pack(side=tk.LEFT, padx=(0, 10))

        self.ssh_btn = ttk.Button(
            ssh_frame, text="SSH", command=self._launch_ssh, style="Toolbar.TButton"
        )
        self.ssh_btn.pack(side=tk.LEFT, padx=(0, 5))
        self._add_tooltip(self.ssh_btn, "Launch SSH connection")

        self.putty_btn = ttk.Button(
            ssh_frame, text="PuTTY", command=self._launch_putty, style="Toolbar.TButton"
        )
        self.putty_btn.pack(side=tk.LEFT, padx=(0, 5))
        self._add_tooltip(self.putty_btn, "Launch PuTTY connection")

        self.putty_session_btn = ttk.Button(
            ssh_frame,
            text="PuTTY Session",
            command=self._launch_putty_session,
            style="Toolbar.TButton",
        )
        self.putty_session_btn.pack(side=tk.LEFT, padx=(0, 5))
        self._add_tooltip(self.putty_session_btn, "Launch PuTTY with saved session")

        # Second row - Copy buttons
        second_row = ttk.Frame(toolbar)
        second_row.pack(fill=tk.X)

        # Copy buttons group
        copy_frame = ttk.Frame(second_row)
        copy_frame.pack(side=tk.LEFT)

        self.copy_username_btn = ttk.Button(
            copy_frame,
            text="Copy User (Ctrl+U)",
            command=self._copy_username,
            style="Toolbar.TButton",
        )
        self.copy_username_btn.pack(side=tk.LEFT, padx=(0, 5))
        self._add_tooltip(self.copy_username_btn, "Copy username to clipboard (Ctrl+U)")

        self.copy_password_btn = ttk.Button(
            copy_frame,
            text="Copy Pass (Ctrl+P)",
            command=self._copy_password,
            style="Toolbar.TButton",
        )
        self.copy_password_btn.pack(side=tk.LEFT, padx=(0, 5))
        self._add_tooltip(self.copy_password_btn, "Copy password to clipboard (Ctrl+P)")

        self.copy_host_btn = ttk.Button(
            copy_frame,
            text="Copy Host (Ctrl+H)",
            command=self._copy_host,
            style="Toolbar.TButton",
        )
        self.copy_host_btn.pack(side=tk.LEFT, padx=(0, 5))
        self._add_tooltip(self.copy_host_btn, "Copy host to clipboard (Ctrl+H)")

        self.copy_port_btn = ttk.Button(
            copy_frame,
            text="Copy Port (Ctrl+O)",
            command=self._copy_port,
            style="Toolbar.TButton",
        )
        self.copy_port_btn.pack(side=tk.LEFT, padx=(0, 5))
        self._add_tooltip(self.copy_port_btn, "Copy port to clipboard (Ctrl+O)")

        # Store button references for state management
        self.action_buttons = [
            self.delete_btn,
            self.ssh_btn,
            self.putty_btn,
            self.putty_session_btn,
            self.copy_username_btn,
            self.copy_password_btn,
            self.copy_host_btn,
            self.copy_port_btn,
        ]

        # Initially disable action buttons (no server selected)
        self._update_button_states(False)

    def _create_status_bar(self):
        """Create the status bar at the bottom of the window."""
        self.status_var = tk.StringVar()
        self.status_var.set("Ready")

        status_bar = ttk.Label(
            self.root, textvariable=self.status_var, relief=tk.SUNKEN, anchor=tk.W
        )
        status_bar.grid(row=1, column=0, sticky="ew", padx=5, pady=(0, 5))

    def _create_context_menu(self):
        """Create the right-click context menu for the server list."""
        self.context_menu = tk.Menu(self.root, tearoff=0)

        # SSH options
        self.context_menu.add_command(label="Launch SSH", command=self._launch_ssh)
        self.context_menu.add_command(label="Launch PuTTY", command=self._launch_putty)
        self.context_menu.add_command(
            label="Launch PuTTY Session", command=self._launch_putty_session
        )

        self.context_menu.add_separator()

        # Copy options
        self.context_menu.add_command(
            label="Copy Username", command=self._copy_username
        )
        self.context_menu.add_command(
            label="Copy Password", command=self._copy_password
        )
        self.context_menu.add_command(label="Copy Host", command=self._copy_host)
        self.context_menu.add_command(label="Copy Port", command=self._copy_port)

        self.context_menu.add_separator()

        # Management options
        self.context_menu.add_command(
            label="Delete Server", command=self._delete_server
        )

    def _show_context_menu(self, event):
        """
        Show the context menu at the cursor position.

        Args:
            event: The right-click event
        """
        try:
            # Select the item under the cursor
            item = self.server_tree.identify_row(event.y)
            if item:
                self.server_tree.selection_set(item)
                self.server_tree.focus(item)

                # Update selected server ID
                item_values = self.server_tree.item(item)["values"]
                if item_values:
                    self.selected_server_id = item_values[0]

                    # Show context menu at cursor position
                    self.context_menu.post(event.x_root, event.y_root)
            else:
                # Clear selection if clicked on empty area
                self.server_tree.selection_remove(self.server_tree.selection())
                self.selected_server_id = None

        except Exception as e:
            print(f"Error showing context menu: {e}")
            self.update_status("Error showing context menu")

    def _setup_keyboard_shortcuts(self):
        """Set up keyboard shortcuts for common operations and accessibility."""
        # Copy shortcuts
        self.root.bind("<Control-u>", lambda e: self._copy_username())
        self.root.bind("<Control-p>", lambda e: self._copy_password())
        self.root.bind("<Control-h>", lambda e: self._copy_host())
        self.root.bind("<Control-o>", lambda e: self._copy_port())

        # Management shortcuts
        self.root.bind("<Control-n>", lambda e: self._add_server())
        self.root.bind("<Delete>", lambda e: self._delete_server())
        self.root.bind("<F5>", lambda e: self.refresh_servers())

        # SSH shortcuts
        self.root.bind("<Control-Return>", lambda e: self._launch_ssh())
        self.root.bind("<Control-Shift-Return>", lambda e: self._launch_putty())

        # Navigation shortcuts
        self.root.bind("<Control-Tab>", self._cycle_focus)
        self.root.bind(
            "<Control-Shift-Tab>", lambda e: self._cycle_focus(e, reverse=True)
        )

        # Accessibility shortcuts
        self.root.bind("<F1>", self._show_help)
        self.root.bind("<Alt-F4>", lambda e: self.on_exit())

        # Focus management
        self.root.bind("<Control-l>", lambda e: self.server_tree.focus_set())

    def _cycle_focus(self, event, reverse=False):
        """Cycle focus between main UI elements."""
        try:
            current_focus = self.root.focus_get()
            focusable_widgets = [self.server_tree]

            # Add toolbar buttons to focus cycle
            for button in self.action_buttons:
                if button.cget("state") == "normal":
                    focusable_widgets.append(button)

            if current_focus in focusable_widgets:
                current_index = focusable_widgets.index(current_focus)
                if reverse:
                    next_index = (current_index - 1) % len(focusable_widgets)
                else:
                    next_index = (current_index + 1) % len(focusable_widgets)
                focusable_widgets[next_index].focus_set()
            else:
                # Default to server tree
                self.server_tree.focus_set()
        except Exception as e:
            print(f"Focus cycle error: {e}")

    def _show_help(self, event=None):
        """Show keyboard shortcuts help dialog."""
        help_text = """Keyboard Shortcuts:

Server Management:
• Ctrl+N - Add new server
• Delete - Delete selected server
• F5 - Refresh server list

Copy Operations:
• Ctrl+U - Copy username
• Ctrl+P - Copy password  
• Ctrl+H - Copy host
• Ctrl+O - Copy port

SSH Operations:
• Ctrl+Enter - Launch SSH
• Ctrl+Shift+Enter - Launch PuTTY
• Double-click - Launch SSH

Navigation:
• Tab - Move between controls
• Ctrl+Tab - Cycle focus
• Ctrl+L - Focus server list
• Enter/Space - Activate selected item

General:
• F1 - Show this help
• Alt+F4 - Exit application
• Esc - Cancel dialogs"""

        messagebox.showinfo("Keyboard Shortcuts", help_text, parent=self.root)

    def _launch_ssh(self):
        """Launch SSH connection for the selected server with enhanced error handling."""
        if not self._validate_server_selection("launch SSH connection"):
            return

        server_name = "Unknown"
        try:
            # Show loading feedback
            self.show_info("Launching SSH connection...", duration=1000)

            # Get server details
            server_details = asyncio.run(
                self.server_manager.get_server_details(self.selected_server_id)
            )

            if not server_details:
                self.show_error(
                    "Failed to retrieve server details. The server may have been deleted."
                )
                return

            server_name = server_details.get("name", "Unknown")

            # Validate server details before launching
            if not server_details.get("host"):
                self.show_error(
                    f"Server '{server_name}' has no host configured. Please edit the server details."
                )
                return

            if not server_details.get("username"):
                self.show_warning(
                    f"Server '{server_name}' has no username configured. SSH may fail."
                )

            # Convert server details to expected format for SSH launcher
            ssh_server_details = {
                "Name": server_details.get("name", ""),
                "Username": server_details.get("username", ""),
                "Host": server_details.get("host", ""),
                "Port": server_details.get("port", "22"),
                "Password": server_details.get("password", ""),
            }

            # Launch SSH connection
            success = self.ssh_launcher.launch_ssh(ssh_server_details)

            if success:
                self.show_success(
                    f"SSH connection launched for '{server_name}'. Password copied to clipboard.",
                    show_dialog=True,
                )
            else:
                error_msg = (
                    f"Failed to launch SSH connection for '{server_name}'.\n\n"
                    "Possible causes:\n"
                    "• SSH client not installed or not in PATH\n"
                    "• Terminal application not available\n"
                    "• System permissions issue\n\n"
                    "Please check your SSH client installation."
                )
                self.show_error(error_msg)

        except asyncio.TimeoutError:
            self.handle_operation_error(
                f"SSH launch for '{server_name}'", "Operation timed out"
            )
        except Exception as e:
            self.handle_operation_error(
                f"SSH launch for '{server_name}'", e, show_details=True
            )

    def _launch_putty(self):
        """Launch PuTTY connection for the selected server with enhanced error handling."""
        if not self._validate_server_selection("launch PuTTY connection"):
            return

        server_name = "Unknown"
        try:
            # Show loading feedback
            self.show_info("Launching PuTTY connection...", duration=1000)

            # Get server details
            server_details = asyncio.run(
                self.server_manager.get_server_details(self.selected_server_id)
            )

            if not server_details:
                self.show_error(
                    "Failed to retrieve server details. The server may have been deleted."
                )
                return

            server_name = server_details.get("name", "Unknown")

            # Validate server details
            if not server_details.get("host"):
                self.show_error(
                    f"Server '{server_name}' has no host configured. Please edit the server details."
                )
                return

            # Convert server details to expected format for SSH launcher
            ssh_server_details = {
                "Name": server_details.get("name", ""),
                "Username": server_details.get("username", ""),
                "Host": server_details.get("host", ""),
                "Port": server_details.get("port", "22"),
                "Password": server_details.get("password", ""),
            }

            # Launch PuTTY connection
            success = self.ssh_launcher.launch_putty(
                ssh_server_details, use_session=False
            )

            if success:
                self.show_success(
                    f"PuTTY connection launched for '{server_name}'. Password copied to clipboard.",
                    show_dialog=True,
                )
            else:
                error_msg = (
                    f"Failed to launch PuTTY connection for '{server_name}'.\n\n"
                    "Possible causes:\n"
                    "• PuTTY not installed or not in PATH\n"
                    "• PuTTY executable not found\n"
                    "• System permissions issue\n\n"
                    "Please install PuTTY or check your installation."
                )
                self.show_error(error_msg)

        except Exception as e:
            self.handle_operation_error(
                f"PuTTY launch for '{server_name}'", e, show_details=True
            )

    def _launch_putty_session(self):
        """Launch PuTTY using saved session for the selected server with enhanced error handling."""
        if not self._validate_server_selection("launch PuTTY session"):
            return

        server_name = "Unknown"
        try:
            # Show loading feedback
            self.show_info("Launching PuTTY session...", duration=1000)

            # Get server details
            server_details = asyncio.run(
                self.server_manager.get_server_details(self.selected_server_id)
            )

            if not server_details:
                self.show_error(
                    "Failed to retrieve server details. The server may have been deleted."
                )
                return

            server_name = server_details.get("name", "Unknown")

            # Convert server details to expected format for SSH launcher
            ssh_server_details = {
                "Name": server_details.get("name", ""),
                "Username": server_details.get("username", ""),
                "Host": server_details.get("host", ""),
                "Port": server_details.get("port", "22"),
                "Password": server_details.get("password", ""),
            }

            # Launch PuTTY with session
            success = self.ssh_launcher.launch_putty(
                ssh_server_details, use_session=True
            )

            if success:
                self.show_success(
                    f"PuTTY session launched for '{server_name}'. Password copied to clipboard.",
                    show_dialog=True,
                )
            else:
                error_msg = (
                    f"Failed to launch PuTTY session for '{server_name}'.\n\n"
                    "Possible causes:\n"
                    "• PuTTY not installed or not in PATH\n"
                    "• PuTTY session '{server_name}' does not exist\n"
                    "• Session configuration is invalid\n\n"
                    "Please create a PuTTY session with the same name as your server, "
                    "or use the regular PuTTY launch option."
                )
                self.show_error(error_msg)

        except Exception as e:
            self.handle_operation_error(
                f"PuTTY session launch for '{server_name}'", e, show_details=True
            )

    def _validate_server_selection(self, operation="perform this operation"):
        """
        Validate that a server is selected for operations with enhanced feedback.

        Args:
            operation: Description of the operation being attempted

        Returns:
            bool: True if a server is selected, False otherwise
        """
        if not self.selected_server_id:
            self.show_warning(
                f"Please select a server from the list to {operation}.\n\n"
                f"💡 Tip: Click on a server in the list to select it, "
                f"then try the operation again."
            )
            return False
        return True

    def _copy_username(self):
        """Copy the username of the selected server to clipboard."""
        self._copy_server_field("username", "Username")

    def _copy_password(self):
        """Copy the password of the selected server to clipboard."""
        self._copy_server_field("password", "Password")

    def _copy_host(self):
        """Copy the host of the selected server to clipboard."""
        self._copy_server_field("host", "Host")

    def _copy_port(self):
        """Copy the port of the selected server to clipboard."""
        self._copy_server_field("port", "Port")

    def _copy_server_field(self, field_name: str, field_display_name: str):
        """
        Copy a specific field from the selected server to clipboard with enhanced error handling.

        Args:
            field_name: The field name to copy (username, password, host, port)
            field_display_name: Display name for user messages
        """
        # Check if a server is selected
        if not self.selected_server_id:
            self.show_warning(
                f"Please select a server to copy {field_display_name.lower()}."
            )
            return

        server_name = "Unknown"
        try:
            # Show brief loading feedback for longer operations
            self.show_info(f"Copying {field_display_name.lower()}...", duration=500)

            # Get server details
            server_details = asyncio.run(
                self.server_manager.get_server_details(self.selected_server_id)
            )

            if not server_details:
                self.show_error(
                    "Failed to retrieve server details. The server may have been deleted."
                )
                return

            server_name = server_details.get("name", "Unknown")

            # Get the field value (case-insensitive lookup)
            field_value = None
            for key, value in server_details.items():
                if key.lower() == field_name.lower():
                    field_value = value
                    break

            if field_value is None or field_value == "":
                self.show_warning(
                    f"{field_display_name} is empty for server '{server_name}'. "
                    f"Please edit the server to add this information."
                )
                return

            # Validate field value
            if field_name.lower() == "port":
                try:
                    port_num = int(field_value)
                    if not (1 <= port_num <= 65535):
                        self.show_warning(
                            f"Invalid port number ({field_value}) for server '{server_name}'."
                        )
                        return
                except ValueError:
                    self.show_warning(
                        f"Invalid port format ({field_value}) for server '{server_name}'."
                    )
                    return

            # Copy to clipboard using SSH launcher's clipboard functionality
            success = self.ssh_launcher.copy_to_clipboard(str(field_value))

            if success:
                # Show success feedback with auto-clear
                self.show_success(
                    f"{field_display_name} for '{server_name}' copied to clipboard",
                    duration=2000,
                )

                # Additional security notice for password
                if field_name.lower() == "password":
                    self.show_info(
                        "Password copied. For security, clipboard will be cleared automatically.",
                        duration=5000,
                    )
                    # Clear clipboard after 30 seconds for security
                    self.root.after(30000, lambda: self._clear_clipboard_safely())

            else:
                error_msg = (
                    f"Failed to copy {field_display_name.lower()} to clipboard.\n\n"
                    "Possible causes:\n"
                    "• Clipboard access denied by system\n"
                    "• Another application is using the clipboard\n"
                    "• System clipboard service unavailable\n\n"
                    "Please try again or copy the value manually."
                )
                self.show_error(error_msg)

        except Exception as e:
            self.handle_operation_error(
                f"copying {field_display_name.lower()} for '{server_name}'",
                e,
                show_details=True,
            )

    def _clear_clipboard_safely(self):
        """Safely clear clipboard for security."""
        try:
            self.ssh_launcher.copy_to_clipboard("")
            self.show_info("Clipboard cleared for security", duration=2000)
        except Exception as e:
            print(f"Could not clear clipboard: {e}")

    def _add_server(self):
        """Open the add server dialog with enhanced error handling."""
        try:
            from vaultv2.add_server_dialog import AddServerDialog

            # Show loading feedback
            self.show_info("Opening add server dialog...", duration=1000)

            dialog = AddServerDialog(self.root, self.server_manager)

            # Wait for dialog to complete
            self.root.wait_window(dialog.dialog)

            # Check dialog result and provide feedback
            if hasattr(dialog, "result"):
                if dialog.result == "saved":
                    self.show_success("Server added successfully!", show_dialog=True)
                    # Refresh server list after adding
                    self._refresh_server_list()
                elif dialog.result == "error":
                    self.show_error("Failed to add server. Please try again.")
                # If cancelled, no feedback needed

        except ImportError as e:
            self.show_error(
                "Add server dialog is not available. Please check the installation.",
                show_dialog=True,
            )
            print(f"Import error: {e}")
        except Exception as e:
            self.handle_operation_error(
                "opening add server dialog", e, show_details=True
            )

    def _delete_server(self):
        """Delete the selected server with enhanced confirmation and error handling."""
        # Check if a server is selected
        if not self.selected_server_id:
            self.show_warning("Please select a server to delete.")
            return

        server_name = "Unknown"
        try:
            # Get server details for confirmation
            server_details = asyncio.run(
                self.server_manager.get_server_details(self.selected_server_id)
            )

            if not server_details:
                self.show_error(
                    "Selected server not found. It may have already been deleted."
                )
                self._refresh_server_list()  # Refresh to sync with database
                return

            server_name = server_details.get("name", "Unknown")
            server_host = server_details.get("host", "Unknown")

            # Enhanced confirmation dialog with more details
            confirmation_message = (
                f"Are you sure you want to delete the server '{server_name}'?\n\n"
                f"Server details:\n"
                f"• Name: {server_name}\n"
                f"• Host: {server_host}\n"
                f"• Username: {server_details.get('username', 'N/A')}\n\n"
                f"⚠️ This action cannot be undone!\n"
                f"All stored credentials for this server will be permanently lost."
            )

            if not self.confirm_action(confirmation_message, "Confirm Server Deletion"):
                self.show_info("Server deletion cancelled.")
                return

            # Show deletion progress
            self.show_info(f"Deleting server '{server_name}'...", duration=2000)

            # Delete the server
            success = asyncio.run(
                self.server_manager.delete_server(self.selected_server_id)
            )

            if success:
                # Clear selection
                self.selected_server_id = None
                self._update_button_states(False)

                # Refresh the server list
                self._refresh_server_list()

                # Show success feedback
                self.show_success(
                    f"Server '{server_name}' has been deleted successfully.",
                    show_dialog=True,
                )
            else:
                self.show_error(
                    f"Failed to delete server '{server_name}'. "
                    f"The server may be in use or there may be a database issue."
                )

        except Exception as e:
            self.handle_operation_error(
                f"deleting server '{server_name}'", e, show_details=True
            )

    def _placeholder_command(self):
        """Placeholder command for buttons that will be implemented in future tasks."""
        messagebox.showinfo(
            "Not Implemented", "This feature will be implemented in upcoming tasks."
        )

    def _show_about(self):
        """Show about dialog."""
        messagebox.showinfo(
            "About Vault", "Vault GUI v2.0\nSecure Server Credential Manager"
        )

    def update_status(self, message):
        """Update the status bar message."""
        if hasattr(self, "status_var"):
            self.status_var.set(message)

    def on_exit(self):
        """Clean shutdown and database connection closure."""
        try:
            self.is_running = False

            # Close server manager and database connections
            if self.server_manager:
                # The server manager will handle its own cleanup
                self.server_manager = None

            # Clear sensitive data
            if self.encryption_key:
                self.encryption_key = None

            # Destroy the root window
            if self.root:
                self.root.quit()
                self.root.destroy()

        except Exception as e:
            # Log error but don't show dialog during shutdown
            print(f"Error during shutdown: {e}")
        finally:
            sys.exit(0)


if __name__ == "__main__":
    app = MainApplication()
    app.run()
