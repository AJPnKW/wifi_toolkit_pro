# ============================================================
# File: layout.py
# Version: 0.1.0
# Author: Andrew (AJPnKW)
# Created: 2025-09-13
# Description: GUI layout and launcher for wifi_toolkit_pro
# ============================================================

# [0] Imports
import tkinter as tk
from tkinter import ttk, messagebox
from gui.workflow import run_workflow

# [1] Launch GUI

# [1.1] launch_gui()
def launch_gui():
    """
    Initializes and launches the main GUI window.
    """
    root = tk.Tk()
    root.title("WiFi Toolkit Pro")
    root.geometry("600x500")

    # [1.1.1] Header
    header = ttk.Label(root, text="WiFi Toolkit Pro", font=("Arial", 18))
    header.pack(pady=10)

    # [1.1.2] Mode Selection
    mode_var = tk.StringVar(value="simulate")
    ttk.Label(root, text="Select Mode:").pack()
    for mode in ["simulate", "dry-run", "live"]:
        ttk.Radiobutton(root, text=mode.capitalize(), variable=mode_var, value=mode).pack()

    # [1.1.3] Workflow Button
    ttk.Button(root, text="Start Workflow", command=lambda: run_workflow(mode_var.get())).pack(pady=20)

    # [1.1.4] Menu Bar
    menu = tk.Menu(root)
    root.config(menu=menu)
    help_menu = tk.Menu(menu, tearoff=0)
    help_menu.add_command(label="About", command=lambda: messagebox.showinfo("About", "WiFi Toolkit Pro v0.1"))
    help_menu.add_command(label="Help", command=lambda: messagebox.showinfo("Help", "Select mode and click Start Workflow."))
    menu.add_cascade(label="Help", menu=help_menu)

	# [1.1.5] Mentorship Mode Toggle
	mentorship_var = tk.BooleanVar(value=True)
	ttk.Checkbutton(root, text="Mentorship Mode", variable=mentorship_var).pack()

	# [1.1.6] Tooltip Example
	def show_tooltip(widget, text):
	    def on_enter(e):
		tooltip = tk.Toplevel()
		tooltip.wm_overrideredirect(True)
		tooltip.geometry(f"+{e.x_root+10}+{e.y_root+10}")
		label = tk.Label(tooltip, text=text, background="yellow", relief="solid", borderwidth=1)
		label.pack()
		widget.tooltip = tooltip
	    def on_leave(e):
		if hasattr(widget, 'tooltip'):
		    widget.tooltip.destroy()
	    widget.bind("<Enter>", on_enter)
	    widget.bind("<Leave>", on_leave)

	# Apply tooltip to Start Workflow button
	start_button = ttk.Button(root, text="Start Workflow", command=lambda: run_workflow(mode_var.get()))
	start_button.pack(pady=20)
	show_tooltip(start_button, "Click to begin diagnostics, tuning, and export steps.")

    root.mainloop()
