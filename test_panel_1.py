import tkinter as tk
from tkinter import ttk, messagebox
from database import get_all_tests, get_test_by_name, check_calibration_status
from database import update_blank_calibration, update_standard_calibration
import water_rgb

# Colors
BG = "#f3f4f6"
CARD = "#ffffff"
TEXT = "#1f2937"
ACCENT = "#2563eb"
SUCCESS = "#10b981"
DANGER = "#ef4444"
WARNING = "#f59e0b"
BTN = "#e5e7eb"


def show_test_panel_1(app_instance):
    """
    Test Panel 1: For running Blank and Standard calibrations
    Uses SEQUENTIAL EXECUTION based on test configuration
    """
    app_instance.clear_window()
    
    # Panel management
    if not hasattr(app_instance, 'panel1_data'):
        app_instance.panel1_data = {"Panel 1": []}
        app_instance.current_panel1_idx = 0
    
    # Top bar with panel tabs
    top_bar = tk.Frame(app_instance.root, bg=CARD, height=60, bd=1, relief="solid")
    top_bar.pack(fill="x", padx=10, pady=5)
    top_bar.pack_propagate(False)
    
    tab_container = tk.Frame(top_bar, bg=CARD)
    tab_container.pack(side="left", padx=10, pady=5)
    
    # Panel tabs
    panel_names = list(app_instance.panel1_data.keys())
    for idx, panel_name in enumerate(panel_names):
        is_active = (idx == app_instance.current_panel1_idx)
        bg_color = ACCENT if is_active else BTN
        fg_color = "white" if is_active else TEXT
        
        tk.Button(tab_container, text=panel_name, bg=bg_color,
                 fg=fg_color, font=("Arial", 10, "bold"),
                 width=12, bd=0, relief="flat",
                 command=lambda i=idx: switch_panel(app_instance, i)).pack(side="left", padx=3)
    
    # Add Panel button
    tk.Button(tab_container, text="+ Add Panel", bg=SUCCESS,
              fg="white", font=("Arial", 9, "bold"), bd=0,
              command=lambda: add_panel(app_instance)).pack(side="left", padx=10)
    
    # Remove Panel button
    if len(app_instance.panel1_data) > 1:
        tk.Button(tab_container, text="✕ Remove", bg=DANGER,
                  fg="white", font=("Arial", 9, "bold"), bd=0,
                  command=lambda: remove_panel(app_instance)).pack(side="left")
    
    # Title
    tk.Label(app_instance.root, text="TEST PANEL 1 - Calibration Panel",
             font=("Arial", 20, "bold"), bg=BG, fg=ACCENT).pack(pady=10)
    
    # Main container
    content = tk.Frame(app_instance.root, bg=BG)
    content.pack(fill="both", expand=True, padx=10, pady=5)
    
    # Table frame
    table_frame = tk.Frame(content, bg=CARD, bd=2, relief="ridge")
    table_frame.pack(fill="both", expand=True)
    
    # Headers
    headers = ["Tube No.", "Test", "Sample", "Result"]
    for col, header in enumerate(headers):
        tk.Label(table_frame, text=header, bg=CARD, fg=ACCENT,
                 font=("Arial", 11, "bold"), width=25, bd=1,
                 relief="solid").grid(row=0, column=col, sticky="ew", padx=1, pady=1)
    
    # Get all tests
    all_tests = get_all_tests()
    
    # Create 20 tubes
    tube_widgets = []
    
    for i in range(1, 21):
        row_data = {}
        
        # Tube number
        tk.Label(table_frame, text=f"Tube {i}", bg=CARD, fg=TEXT,
                 font=("Arial", 9, "bold"), bd=1, relief="solid").grid(
                 row=i, column=0, sticky="ew", padx=1, pady=1)
        
        # Test dropdown
        test_combo = ttk.Combobox(table_frame, width=23, state="readonly",
                                  values=all_tests, font=("Arial", 9))
        test_combo.grid(row=i, column=1, padx=3, pady=2)
        row_data['test'] = test_combo
        
        # Sample dropdown
        sample_combo = ttk.Combobox(table_frame, width=23, state="readonly",
                                    font=("Arial", 9))
        sample_combo.grid(row=i, column=2, padx=3, pady=2)
        row_data['sample'] = sample_combo
        
        # Result label
        result_label = tk.Label(table_frame, text="", bg="white", fg=TEXT,
                                font=("Arial", 9), width=25, bd=1,
                                relief="sunken", anchor="w", padx=3)
        result_label.grid(row=i, column=3, padx=3, pady=2)
        row_data['result'] = result_label
        
        # Update sample options when test selected
        def update_sample_options(event, test_w=test_combo, sample_w=sample_combo, 
                                 result_w=result_label):
            test_name = test_w.get()
            if test_name:
                test_info = get_test_by_name(test_name)
                calibration_status = check_calibration_status(test_name)
                
                options = []
                
                if test_info and test_info['blank'] and not calibration_status['blank']:
                    options.append("Blank")
                
                if not calibration_status['standard']:
                    options.append("Standard")
                
                if not options:
                    options = ["Already Calibrated"]
                    result_w.config(text="✓ Calibrated", fg=SUCCESS)
                else:
                    result_w.config(text="", fg=TEXT)
                
                sample_w['values'] = options
                sample_w.set('')
            else:
                sample_w['values'] = []
                sample_w.set('')
                result_w.config(text='')
        
        test_combo.bind("<<ComboboxSelected>>", update_sample_options)
        
        tube_widgets.append(row_data)
    
    # Action buttons
    btn_frame = tk.Frame(app_instance.root, bg=BG)
    btn_frame.pack(pady=10)
    
    def copy_to_all():
        if not tube_widgets:
            return
        
        first_tube = tube_widgets[0]
        test_val = first_tube['test'].get()
        sample_val = first_tube['sample'].get()
        
        if not test_val:
            messagebox.showwarning("Copy", "First tube must have a test selected!")
            return
        
        for tube in tube_widgets[1:]:
            tube['test'].set(test_val)
            tube['test'].event_generate("<<ComboboxSelected>>")
            tube['sample'].set(sample_val)
    
    def clear_all():
        for tube in tube_widgets:
            tube['test'].set('')
            tube['sample'].set('')
            tube['result'].config(text='', fg=TEXT)
    
    def run_calibrations():
        """Run calibrations sequentially based on test configuration"""
        has_calibrations = False
        
        # First, validate all tubes
        for tube in tube_widgets:
            test_name = tube['test'].get()
            sample_type = tube['sample'].get()
            
            if test_name and sample_type and sample_type != "Already Calibrated":
                has_calibrations = True
                
                if sample_type == "Standard":
                    calibration_status = check_calibration_status(test_name)
                    if not calibration_status['blank']:
                        messagebox.showwarning("Validation", 
                            f"Test '{test_name}': Must run BLANK before STANDARD!")
                        return
        
        if not has_calibrations:
            messagebox.showwarning("Validation", "No calibrations to run!")
            return
        
        # Prepare sequential test configuration
        slot_numbers = []
        timings = []
        iso_list = []
        shutter_list = []
        awb_list = []
        tube_info = []  # Store tube widget references and test info
        
        for idx, tube in enumerate(tube_widgets, 1):
            test_name = tube['test'].get()
            sample_type = tube['sample'].get()
            
            if test_name and sample_type and sample_type != "Already Calibrated":
                test_info = get_test_by_name(test_name)
                
                slot_numbers.append(idx)
                timings.append(test_info.get('delay', 0) or 0)
                iso_list.append(test_info.get('iso', 100.0))
                shutter_list.append(test_info.get('shutter_speed', 1000))
                awb_list.append((3.49, 1.475))  # Default AWB values
                
                tube_info.append({
                    'tube': tube,
                    'test_name': test_name,
                    'sample_type': sample_type,
                    'test_info': test_info
                })
        
        # Load test configuration
        water_rgb.load_test(
            slot_numbers=slot_numbers,
            timings=timings,
            iso_list=iso_list,
            shutter_list=shutter_list,
            awb_list=awb_list
        )
        
        # Define callback for when each slot completes
        def on_rgb_captured(slot_num, rgb_values, timestamp):
            """Called when RGB capture completes for a slot"""
            # Find the corresponding tube info
            slot_idx = slot_numbers.index(slot_num)
            info = tube_info[slot_idx]
            
            tube = info['tube']
            test_name = info['test_name']
            sample_type = info['sample_type']
            test_info = info['test_info']
            
            try:
                water_rgb_vals = test_info['water_rgb']
                
                if sample_type == "Blank":
                    blank_rgb_vals = test_info['blank_rgb']
                    absorbance = water_rgb.calculate_absorbance(rgb_values, water_rgb_vals, water_rgb_vals)
                    update_blank_calibration(test_name, rgb_values, absorbance)
                    tube['result'].config(text=f"✓ Blank: {absorbance:.4f}", fg=SUCCESS)
                    
                elif sample_type == "Standard":
                    blank_rgb_vals = test_info['blank_rgb']
                    absorbance = water_rgb.calculate_absorbance(rgb_values, water_rgb_vals, blank_rgb_vals)
                    update_standard_calibration(test_name, rgb_values, absorbance)
                    tube['result'].config(text=f"✓ Standard: {absorbance:.4f}", fg=SUCCESS)
                    
            except Exception as e:
                tube['result'].config(text=f"✗ Error: {str(e)}", fg=DANGER)
        
        # Start sequential test
        try:
            thread = water_rgb.start_test(callback=on_rgb_captured)
            messagebox.showinfo("Started", 
                f"Sequential calibration started!\n{len(slot_numbers)} tests will run in order.")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to start test: {str(e)}")
    
    tk.Button(btn_frame, text="CLEAR ALL", width=15, bg=WARNING,
              fg="white", font=("Arial", 11, "bold"),
              command=clear_all).grid(row=0, column=0, padx=8)
    
    tk.Button(btn_frame, text="RUN", width=15, bg=SUCCESS,
              fg="white", font=("Arial", 11, "bold"),
              command=run_calibrations).grid(row=0, column=1, padx=8)
    
    tk.Button(btn_frame, text="COPY TO ALL", width=15, bg=ACCENT,
              fg="white", font=("Arial", 11, "bold"),
              command=copy_to_all).grid(row=0, column=2, padx=8)
    
    tk.Button(btn_frame, text="⬅ BACK", width=15, bg=DANGER,
              fg="white", font=("Arial", 11, "bold"),
              command=app_instance.show_home_page).grid(row=0, column=3, padx=8)


def switch_panel(app_instance, panel_index):
    app_instance.current_panel1_idx = panel_index
    show_test_panel_1(app_instance)


def add_panel(app_instance):
    panel_num = len(app_instance.panel1_data) + 1
    app_instance.panel1_data[f"Panel {panel_num}"] = []
    app_instance.current_panel1_idx = len(app_instance.panel1_data) - 1
    show_test_panel_1(app_instance)


def remove_panel(app_instance):
    if len(app_instance.panel1_data) <= 1:
        messagebox.showwarning("Cannot Remove", "At least one panel must remain!")
        return
    
    if messagebox.askyesno("Remove Panel", "Remove current panel?"):
        panel_names = list(app_instance.panel1_data.keys())
        del app_instance.panel1_data[panel_names[app_instance.current_panel1_idx]]
        app_instance.current_panel1_idx = 0
        show_test_panel_1(app_instance)