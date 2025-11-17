#!/usr/bin/env python3
"""
Debug version of main.py with extensive logging.
"""

import tkinter as tk
from tkinter import ttk, messagebox
import sys
import os
import time


def debug_print(msg):
    """Print debug message with timestamp."""
    print(f"[{time.strftime('%H:%M:%S')}] {msg}")


class DebugMainApp:
    def __init__(self):
        debug_print("Initializing DebugMainApp")
        self.root = None
        self.running = False

    def run(self):
        debug_print("Starting run() method")

        try:
            debug_print("Creating Tk root window")
            self.root = tk.Tk()
            self.root.title("Debug Vault GUI")
            self.root.geometry("500x400")

            debug_print("Setting up window protocol")
            self.root.protocol("WM_DELETE_WINDOW", self.on_close)

            debug_print("Creating widgets")
            self.create_widgets()

            debug_print("Setting running flag")
            self.running = True

            # Add a timer to keep checking if we're still running
            self.check_running()

            debug_print("About to start mainloop")
            self.root.mainloop()
            debug_print("Mainloop ended")

        except Exception as e:
            debug_print(f"Exception in run(): {e}")
            import traceback

            traceback.print_exc()

    def create_widgets(self):
        debug_print("Creating widgets")

        main_frame = ttk.Frame(self.root, padding="20")
        main_frame.pack(fill=tk.BOTH, expand=True)

        title_label = ttk.Label(
            main_frame, text="Debug Vault GUI", font=("Arial", 16, "bold")
        )
        title_label.pack(pady=(0, 20))

        status_label = ttk.Label(main_frame, text="Application is running...")
        status_label.pack(pady=(0, 10))

        # Add multiple buttons to test interaction
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(pady=20)

        test_btn1 = ttk.Button(
            button_frame, text="Test 1", command=lambda: debug_print("Test 1 clicked")
        )
        test_btn1.pack(side=tk.LEFT, padx=5)

        test_btn2 = ttk.Button(
            button_frame, text="Test 2", command=lambda: debug_print("Test 2 clicked")
        )
        test_btn2.pack(side=tk.LEFT, padx=5)

        close_btn = ttk.Button(button_frame, text="Close", command=self.on_close)
        close_btn.pack(side=tk.LEFT, padx=5)

        # Add text area for logs
        log_frame = ttk.LabelFrame(main_frame, text="Debug Log", padding="10")
        log_frame.pack(fill=tk.BOTH, expand=True, pady=(20, 0))

        self.log_text = tk.Text(log_frame, height=10, width=50)
        self.log_text.pack(fill=tk.BOTH, expand=True)

        # Add initial log entry
        self.log_text.insert(tk.END, "GUI created successfully\n")
        self.log_text.insert(tk.END, "Widgets created\n")
        self.log_text.insert(tk.END, "Ready for interaction\n")

        debug_print("Widgets created successfully")

    def check_running(self):
        """Periodically check if app is still running."""
        if self.running and self.root:
            debug_print("App still running...")
            self.root.after(2000, self.check_running)  # Check every 2 seconds

    def on_close(self):
        debug_print("Close requested")
        self.running = False
        if self.root:
            self.root.quit()
            debug_print("Quit called")


def main():
    debug_print("Starting main()")

    # Check Python and Tkinter info
    debug_print(f"Python version: {sys.version}")
    debug_print(f"Python executable: {sys.executable}")

    try:
        import tkinter

        debug_print(f"Tkinter version: {tkinter.TkVersion}")
    except Exception as e:
        debug_print(f"Tkinter info error: {e}")

    app = DebugMainApp()
    app.run()

    debug_print("main() finished")


if __name__ == "__main__":
    main()
