import tkinter as tk
from tkinter import ttk, messagebox
import uuid
from database import get_all_tests, get_test_by_name, check_calibration_status, save_result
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


def show_test_panel_2(app_instance):
    """
    Test Panel 2: For running actual patient samples
    Uses SEQUENTIAL EXECUTION based on test configuration
    """
    app_instance.clear_window()
    
    # Panel management
    if not hasattr(app_instance, 'panel2_data'):
        app_instance.panel2_data = {"Panel 1": str(uuid.uuid4())}
        app_instance.current_panel2_idx = 0
    
    # Top bar with panel tabs
    top_bar = tk.Frame(app_instance.root, bg=CARD, height=60, bd=1, relief="solid")
    top_bar.pack(fill="x", padx=10, pady=5)
    top_bar.pack_propagate(False)
    
    tab_container = tk.Frame(top_bar, bg=CARD)
    tab_container.pack(side="left", padx=10, pady=5)
    
    # Panel tabs
    panel_names = list(app_instance.panel2_data.keys())
    current_panel_id = app_instance.panel2_data[panel_names[app_instance.current_panel2_idx]]
    
    for idx, panel_name in enumerate(panel_names):
        is_active = (idx == app_instance.current_panel2_idx)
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
    if len(app_instance.panel2_data) > 1:
        tk.Button(tab_container, text="✕ Remove", bg=DANGER,
                  fg="white", font=("Arial", 9, "bold"), bd=0,
                  command=lambda: remove_panel(app_instance)).pack(side="left")
    
    # Title
    tk.Label(app_instance.root, text="TEST PANEL 2 - Sample Testing Panel",
             font=("Arial", 20, "bold"), bg=BG, fg=ACCENT).pack(pady=10)
    
    # Main container
    content = tk.Frame(app_instance.root, bg=BG)
    content.pack(fill="both", expand=True, padx=10, pady=5)
    
    # Table frame
    table_frame = tk.Frame(content, bg=CARD, bd=2, relief="ridge")
    table_frame.pack(fill="both", expand=True)
    
    # Headers
    headers = ["Tube No.", "Test", "ID", "Sample", "Result"]
    for col, header in enumerate(headers):
        tk.Label(table_frame, text=header, bg=CARD, fg=ACCENT,
                 font=("Arial", 11, "bold"), width=20, bd=1,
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
        test_combo = ttk.Combobox(table_frame, width=18, state="readonly",
                                  values=all_tests, font=("Arial", 9))
        test_combo.grid(row=i, column=1, padx=3, pady=2)
        row_data['test'] = test_combo
        
        # Patient ID entry
        id_entry = tk.Entry(table_frame, width=18, font=("Arial", 9))
        id_entry.grid(row=i, column=2, padx=3, pady=2)
        row_data['id'] = id_entry
        
        # Sample dropdown
        sample_combo = ttk.Combobox(table_frame, width=18, state="readonly",
                                    font=("Arial", 9))
        sample_combo.grid(row=i, column=3, padx=3, pady=2)
        row_data['sample'] = sample_combo
        
        # Result label
        result_label = tk.Label(table_frame, text="", bg="white", fg=TEXT,
                                font=("Arial", 9), width=20, bd=1,
                                relief="sunken", anchor="w", padx=3)
        result_label.grid(row=i, column=4, padx=3, pady=2)
        row_data['result'] = result_label
        
        # Update sample options when test selected
        def update_sample_options(event, test_w=test_combo, sample_w=sample_combo, 
                                 result_w=result_label):
            test_name = test_w.get()
            if test_name:
                test_info = get_test_by_name(test_name)
                calibration_status = check_calibration_status(test_name)
                
                if calibration_status['blank'] and calibration_status['standard']:
                    sample_w['values'] = ["Sample"]
                    unit = test_info.get('unit', '')
                    result_w.config(text=f"Unit: {unit}", fg=TEXT)
                else:
                    sample_w['values'] = ["Not Calibrated"]
                    result_w.config(text="⚠ Calibrate first!", fg=DANGER)
                
                sample_w.set('')
            else:
                sample_w['values'] = []
                sample_w.set('')
                result_w.config(text='', fg=TEXT)
        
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
        id_val = first_tube['id'].get()
        sample_val = first_tube['sample'].get()
        
        if not test_val:
            messagebox.showwarning("Copy", "First tube must have a test selected!")
            return
        
        for tube in tube_widgets[1:]:
            tube['test'].set(test_val)
            tube['id'].delete(0, tk.END)
            tube['id'].insert(0, id_val)
            tube['test'].event_generate("<<ComboboxSelected>>")
            tube['sample'].set(sample_val)
    
    def clear_all():
        for tube in tube_widgets:
            tube['test'].set('')
            tube['id'].delete(0, tk.END)
            tube['sample'].set('')
            tube['result'].config(text='', fg=TEXT)
    
    def run_tests():
        """Run sample tests sequentially based on test configuration"""
        has_tests = False
        
        # Validate all tubes first
        for tube in tube_widgets:
            test_name = tube['test'].get()
            sample_type = tube['sample'].get()
            patient_id = tube['id'].get().strip()
            
            if test_name and sample_type:
                has_tests = True
                
                if sample_type == "Not Calibrated":
                    messagebox.showwarning("Validation", 
                        f"Test '{test_name}' not calibrated! Run Blank + Standard first.")
                    return
                
                if not patient_id:
                    messagebox.showwarning("Validation", "Please provide Patient ID!")
                    return
        
        if not has_tests:
            messagebox.showwarning("Validation", "No tests to run!")
            return
        
        # Prepare sequential test configuration
        slot_numbers = []
        timings = []
        iso_list = []
        shutter_list = []
        awb_list = []
        tube_info = []
        
        for idx, tube in enumerate(tube_widgets, 1):
            test_name = tube['test'].get()
            sample_type = tube['sample'].get()
            patient_id = tube['id'].get().strip()
            
            if test_name and sample_type == "Sample" and patient_id:
                test_info = get_test_by_name(test_name)
                
                slot_numbers.append(idx)
                timings.append(test_info.get('delay', 0) or 0)
                iso_list.append(test_info.get('iso', 100.0))
                shutter_list.append(test_info.get('shutter_speed', 1000))
                awb_list.append((3.49, 1.475))
                
                tube_info.append({
                    'tube': tube,
                    'tube_no': idx,
                    'test_name': test_name,
                    'patient_id': patient_id,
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
            slot_idx = slot_numbers.index(slot_num)
            info = tube_info[slot_idx]
            
            tube = info['tube']
            tube_no = info['tube_no']
            test_name = info['test_name']
            patient_id = info['patient_id']
            test_info = info['test_info']
            
            try:
                water_rgb_vals = test_info['water_rgb']
                blank_rgb_vals = test_info['blank_rgb']
                
                # Calculate sample absorbance
                sample_absorbance = water_rgb.calculate_absorbance(
                    rgb_values, water_rgb_vals, blank_rgb_vals
                )
                
                # Calculate concentration
                standard_absorbance = test_info['standard_absorbance']
                standard_concentration = test_info['std_conc']
                
                concentration = water_rgb.calculate_concentration(
                    sample_absorbance, 
                    standard_absorbance, 
                    standard_concentration
                )
                
                # Round to decimal places
                decimal = test_info.get('decimal', 2)
                concentration = round(concentration, decimal)
                
                unit = test_info.get('unit', '')
                
                # Update UI
                tube['result'].config(text=f"{concentration} {unit}", fg=SUCCESS)
                
                # Save to database
                save_result(
                    panel_id=current_panel_id,
                    panel_name=f"Panel {app_instance.current_panel2_idx + 1}",
                    tube_no=tube_no,
                    test_name=test_name,
                    patient_id=patient_id,
                    sample_type="Sample",
                    result_value=concentration,
                    unit=unit
                )
                
            except Exception as e:
                tube['result'].config(text=f"✗ Error: {str(e)}", fg=DANGER)
        
        # Start sequential test
        try:
            thread = water_rgb.start_test(callback=on_rgb_captured)
            messagebox.showinfo("Started", 
                f"Sequential sample testing started!\n{len(slot_numbers)} tests will run in order.")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to start test: {str(e)}")
    
    tk.Button(btn_frame, text="CLEAR ALL", width=15, bg=WARNING,
              fg="white", font=("Arial", 11, "bold"),
              command=clear_all).grid(row=0, column=0, padx=8)
    
    tk.Button(btn_frame, text="RUN", width=15, bg=SUCCESS,
              fg="white", font=("Arial", 11, "bold"),
              command=run_tests).grid(row=0, column=1, padx=8)
    
    tk.Button(btn_frame, text="COPY TO ALL", width=15, bg=ACCENT,
              fg="white", font=("Arial", 11, "bold"),
              command=copy_to_all).grid(row=0, column=2, padx=8)
    
    tk.Button(btn_frame, text="⬅ BACK", width=15, bg=DANGER,
              fg="white", font=("Arial", 11, "bold"),
              command=app_instance.show_home_page).grid(row=0, column=3, padx=8)


def switch_panel(app_instance, panel_index):
    app_instance.current_panel2_idx = panel_index
    show_test_panel_2(app_instance)


def add_panel(app_instance):
    panel_num = len(app_instance.panel2_data) + 1
    app_instance.panel2_data[f"Panel {panel_num}"] = str(uuid.uuid4())
    app_instance.current_panel2_idx = len(app_instance.panel2_data) - 1
    show_test_panel_2(app_instance)


def remove_panel(app_instance):
    if len(app_instance.panel2_data) <= 1:
        messagebox.showwarning("Cannot Remove", "At least one panel must remain!")
        return
    
    if messagebox.askyesno("Remove Panel", "Remove current panel?"):
        panel_names = list(app_instance.panel2_data.keys())
        del app_instance.panel2_data[panel_names[app_instance.current_panel2_idx]]
        app_instance.current_panel2_idx = 0
        show_test_panel_2(app_instance)