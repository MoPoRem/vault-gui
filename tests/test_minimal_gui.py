#!/usr/bin/env python3
"""
Minimal GUI test without any imports that might cause issues.
"""

import tkinter as tk
from tkinter import ttk
import sys


def main():
    print("Creating minimal GUI...")

    try:
        root = tk.Tk()
        root.title("Minimal Test")
        root.geometry("300x200")

        label = tk.Label(root, text="Minimal GUI Test\nThis should stay open")
        label.pack(expand=True)

        def close_app():
            print("Closing application...")
            root.destroy()

        button = tk.Button(root, text="Close", command=close_app)
        button.pack(pady=10)

        print("About to start mainloop...")
        root.mainloop()
        print("Mainloop finished")

    except Exception as e:
        print(f"Error: {e}")
        import traceback

        traceback.print_exc()


if __name__ == "__main__":
    main()
