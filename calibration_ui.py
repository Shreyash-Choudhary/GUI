import tkinter as tk
from tkinter import ttk, messagebox
from water_rgb import capture_water_rgb
from database import get_all_tests, update_water_calibration

# Colors
BG = "#f3f4f6"
CARD = "#ffffff"
TEXT = "#1f2937"
ACCENT = "#2563eb"
SUCCESS = "#10b981"
DANGER = "#ef4444"
WARNING = "#f59e0b"


def show_calibration_page(app_instance):
    """
    Calibration page - Only ONE button: WATER CALIBRATION
    """
    app_instance.clear_window()
    
    # Title
    tk.Label(app_instance.root, text="CALIBRATION",
             font=("Arial", 32, "bold"), bg=BG, fg=ACCENT).pack(pady=100)
    
    # Button frame
    btn_frame = tk.Frame(app_instance.root, bg=BG)
    btn_frame.pack(pady=50)
    
    # Water Calibration button
    tk.Button(btn_frame, text="WATER CALIBRATION", width=25, height=3,
              bg=ACCENT, fg="white", font=("Arial", 16, "bold"),
              command=lambda: show_water_calibration_popup(app_instance)).pack(pady=20)
    
    # Back button
    tk.Button(btn_frame, text="⬅ BACK", width=25, height=2,
              bg=DANGER, fg="white", font=("Arial", 14, "bold"),
              command=app_instance.show_home_page).pack(pady=10)


def show_water_calibration_popup(app_instance):
    """
    Show popup with instruction to place water cuvette
    """
    # Create popup window
    popup = tk.Toplevel(app_instance.root)
    popup.title("Water Calibration")
    popup.geometry("600x350")
    popup.configure(bg=CARD)
    popup.transient(app_instance.root)
    popup.grab_set()
    
    # Center popup
    popup.update_idletasks()
    x = (popup.winfo_screenwidth() // 2) - (600 // 2)
    y = (popup.winfo_screenheight() // 2) - (350 // 2)
    popup.geometry(f"600x350+{x}+{y}")
    
    # Title
    tk.Label(popup, text="WATER CALIBRATION",
             font=("Arial", 22, "bold"), bg=CARD, fg=ACCENT).pack(pady=40)
    
    # Instruction
    instruction_frame = tk.Frame(popup, bg=WARNING, bd=2, relief="ridge")
    instruction_frame.pack(padx=50, pady=30)
    
    tk.Label(instruction_frame, 
             text="Please place a water-filled cuvette in SLOT 1",
             font=("Arial", 14, "bold"), bg=WARNING, fg="white").pack(padx=40, pady=25)
    
    # Button frame
    btn_frame = tk.Frame(popup, bg=CARD)
    btn_frame.pack(pady=40)
    
    def start_calibration():
        popup.destroy()
        run_water_calibration(app_instance)
    
    # CANCEL button
    tk.Button(btn_frame, text="CANCEL", width=18, height=7,
              bg=DANGER, fg="white", font=("Arial", 14, "bold"),
              command=popup.destroy).grid(row=0, column=0, padx=20)
    
    # START button
    tk.Button(btn_frame, text="START", width=18, height=7,
              bg=SUCCESS, fg="white", font=("Arial", 14, "bold"),
              command=start_calibration).grid(row=0, column=1, padx=20)


def run_water_calibration(app_instance):
    """
    Run water calibration with progress bar (1-100%)
    """
    # Create progress window
    progress_window = tk.Toplevel(app_instance.root)
    progress_window.title("Calibrating...")
    progress_window.geometry("500x250")
    progress_window.configure(bg=CARD)
    progress_window.transient(app_instance.root)
    progress_window.grab_set()
    
    # Center window
    progress_window.update_idletasks()
    x = (progress_window.winfo_screenwidth() // 2) - (500 // 2)
    y = (progress_window.winfo_screenheight() // 2) - (250 // 2)
    progress_window.geometry(f"500x250+{x}+{y}")
    
    # Title
    tk.Label(progress_window, text="⏳ Calibrating Water...",
             font=("Arial", 18, "bold"), bg=CARD, fg=ACCENT).pack(pady=30)
    
    # Progress label
    progress_label = tk.Label(progress_window, text="Starting calibration...", 
                              font=("Arial", 13), bg=CARD, fg=TEXT)
    progress_label.pack(pady=15)
    
    # Progress bar
    progress_bar = ttk.Progressbar(progress_window, length=400, mode='determinate')
    progress_bar.pack(pady=15)
    
    progress_window.update()
    
    try:
        # Simulate progress 0-100%
        for i in range(0, 101, 5):
            progress_bar['value'] = i
            progress_label.config(text=f"Calibrating... {i}%")
            progress_window.update()
            progress_window.after(30)  # Small delay for visual effect
        
        # Actually capture water RGB
        progress_label.config(text="Capturing RGB values at different ISO speeds...")
        progress_window.update()
        
        rgb_values = capture_water_rgb()  # This creates water_rgb.csv
        
        # Update all tests with water RGB
        progress_label.config(text="Updating all tests in database...")
        progress_window.update()
        
        all_tests = get_all_tests()
        for test_name in all_tests:
            update_water_calibration(test_name, rgb_values)
        
        progress_window.destroy()
        
        # Show success message
        show_success_message(app_instance)
        
    except Exception as e:
        progress_window.destroy()
        messagebox.showerror("Error", f"Calibration failed: {str(e)}")


def show_success_message(app_instance):
    """
    Show 'WATER CALIBRATION DONE' message
    """
    # Create success window
    success_window = tk.Toplevel(app_instance.root)
    success_window.title("Calibration Complete")
    success_window.geometry("500x300")
    success_window.configure(bg=CARD)
    success_window.transient(app_instance.root)
    success_window.grab_set()
    
    # Center window
    success_window.update_idletasks()
    x = (success_window.winfo_screenwidth() // 2) - (500 // 2)
    y = (success_window.winfo_screenheight() // 2) - (300 // 2)
    success_window.geometry(f"500x300+{x}+{y}")
    
    # Success icon and message
    tk.Label(success_window, text="✓",
             font=("Arial", 60, "bold"), bg=CARD, fg=SUCCESS).pack(pady=30)
    
    tk.Label(success_window, text="WATER CALIBRATION DONE",
             font=("Arial", 20, "bold"), bg=CARD, fg=SUCCESS).pack(pady=20)
    
    tk.Label(success_window, text="Calibration completed successfully!",
             font=("Arial", 13), bg=CARD, fg=TEXT).pack(pady=10)
    
    # OK button
    tk.Button(success_window, text="OK", width=20, height=2,
              bg=SUCCESS, fg="white", font=("Arial", 14, "bold"),
              command=success_window.destroy).pack(pady=30)