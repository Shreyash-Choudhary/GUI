import tkinter as tk
from tkinter import ttk, messagebox
from database import init_database, get_all_tests, get_test_by_name, save_test, update_test, delete_test

# Colors
BG = "#f3f4f6"
CARD = "#ffffff"
TEXT = "#1f2937"
ACCENT = "#2563eb"
BTN = "#e5e7eb"
BTN_ACTIVE = "#d1d5db"
SUCCESS = "#10b981"
DANGER = "#ef4444"
WARNING = "#f59e0b"


class LabTestingApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Lab Testing System")
        self.root.geometry("1400x800")
        self.root.configure(bg=BG)
        
        init_database()
        
        self.show_home_page()

    def clear_window(self):
        """Clear all widgets from window"""
        for widget in self.root.winfo_children():
            widget.destroy()

    def show_home_page(self):
        self.clear_window()
        
        tk.Label(self.root, text="LAB TESTING SYSTEM",
                 font=("Arial", 38, "bold"), bg=BG, fg=ACCENT).pack(pady=80)
        
        button_frame = tk.Frame(self.root, bg=BG)
        button_frame.pack()
        
        btn_config = {
            "font": ("Arial", 15, "bold"),
            "width": 20,
            "height": 2,
            "bd": 0,
            "activebackground": BTN_ACTIVE
        }
        
        tk.Button(button_frame, text="CREATE TEST",
                  bg=BTN, fg=TEXT,
                  command=self.show_create_test_page, **btn_config).grid(
                  row=0, column=0, padx=15, pady=12)
        
        tk.Button(button_frame, text="LIST OF TESTS",
                  bg=BTN, fg=TEXT,
                  command=self.show_list_tests_page, **btn_config).grid(
                  row=0, column=1, padx=15, pady=12)
        
        tk.Button(button_frame, text="CALIBRATION",
                  bg=BTN, fg=TEXT,
                  command=self.show_calibration_page, **btn_config).grid(
                  row=0, column=2, padx=15, pady=12)
        
        tk.Button(button_frame, text="BLANK & STANDARD",
                  bg=BTN, fg=TEXT,
                  command=self.show_test_panel_1, **btn_config).grid(
                  row=1, column=0, padx=15, pady=12, columnspan=1)
        
        tk.Button(button_frame, text="SAMPLE",
                  bg=BTN, fg=TEXT,
                  command=self.show_test_panel_2, **btn_config).grid(
                  row=1, column=1, padx=15, pady=12, columnspan=2)

    def show_create_test_page(self, edit_test_name=None):
        self.clear_window()
        
        canvas = tk.Canvas(self.root, bg="white", highlightthickness=0)
        scrollbar = ttk.Scrollbar(self.root, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg="white")
        
        scrollable_frame.bind("<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        title_text = "EDIT TEST" if edit_test_name else "CREATE TEST"
        tk.Label(scrollable_frame, text=title_text,
                 font=("Arial", 26, "bold"), bg="white", fg=TEXT).pack(pady=25)
        
        form_frame = tk.Frame(scrollable_frame, bg="white", padx=50)
        form_frame.pack()
        
        entries = {}
        row = 0
        
        def add_label(text, row_num):
            tk.Label(form_frame, text=text, bg="white", fg=TEXT,
                     font=("Arial", 11)).grid(row=row_num, column=0, 
                     sticky="w", pady=10, padx=(0, 20))
        
        # Test Name
        add_label("Test Name:", row)
        entries["name"] = tk.Entry(form_frame, width=40, font=("Arial", 10))
        entries["name"].grid(row=row, column=1, sticky="w")
        row += 1
        
        # Method
        add_label("Method:", row)
        entries["method"] = ttk.Combobox(form_frame, values=["TP", "EP", "Kinetic", "Abs"],
                                         width=37, state="readonly")
        entries["method"].grid(row=row, column=1, sticky="w")
        row += 1
        
        # Delay Time (conditional)
        delay_label = tk.Label(form_frame, text="Delay Time (seconds):", 
                               bg="white", fg=TEXT, font=("Arial", 11))
        entries["delay"] = tk.Entry(form_frame, width=40, font=("Arial", 10))
        delay_row = row
        row += 1
        
        def toggle_delay(*args):
            method = entries["method"].get()
            if method in ["EP", "Abs"]:
                delay_label.grid(row=delay_row, column=0, sticky="w", pady=10, padx=(0, 20))
                entries["delay"].grid(row=delay_row, column=1, sticky="w")
            else:
                delay_label.grid_forget()
                entries["delay"].grid_forget()
                entries["delay"].delete(0, tk.END)
        
        entries["method"].bind("<<ComboboxSelected>>", toggle_delay)
        
        # Temperature
        add_label("Temperature (°C):", row)
        entries["temp"] = ttk.Combobox(form_frame, values=[25, 30, 37],
                                       width=37, state="readonly")
        entries["temp"].grid(row=row, column=1, sticky="w")
        row += 1
        
        # Wavelength 1
        add_label("Wavelength 1:", row)
        entries["wave1"] = ttk.Combobox(form_frame, 
                                        values=[340, 405, 492, 505, 510, 545, 578, 630],
                                        width=37, state="readonly")
        entries["wave1"].grid(row=row, column=1, sticky="w")
        row += 1
        
        # Wavelength 2
        add_label("Wavelength 2:", row)
        entries["wave2"] = tk.Entry(form_frame, width=40, font=("Arial", 10))
        entries["wave2"].grid(row=row, column=1, sticky="w")
        row += 1
        
        # Decimal Point
        add_label("Decimal Point:", row)
        entries["decimal"] = ttk.Combobox(form_frame, values=[0, 1, 2],
                                          width=37, state="readonly")
        entries["decimal"].grid(row=row, column=1, sticky="w")
        row += 1
        
        # Measuring Time
        add_label("Measuring Time (seconds):", row)
        entries["time"] = tk.Entry(form_frame, width=40, font=("Arial", 10))
        entries["time"].grid(row=row, column=1, sticky="w")
        row += 1
        
        # QC Checkbox
        entries["qc"] = tk.IntVar()
        tk.Checkbutton(form_frame, text="QC", variable=entries["qc"],
                       bg="white", font=("Arial", 11)).grid(row=row, column=0, 
                       sticky="w", pady=10)
        row += 1
        
        # Low Range
        add_label("Low Range:", row)
        entries["low"] = tk.Entry(form_frame, width=40, font=("Arial", 10))
        entries["low"].grid(row=row, column=1, sticky="w")
        row += 1
        
        # High Range
        add_label("High Range:", row)
        entries["high"] = tk.Entry(form_frame, width=40, font=("Arial", 10))
        entries["high"].grid(row=row, column=1, sticky="w")
        row += 1
        
        # Blank Checkbox
        entries["blank"] = tk.IntVar()
        tk.Checkbutton(form_frame, text="Blank", variable=entries["blank"],
                       bg="white", font=("Arial", 11)).grid(row=row, column=0,
                       sticky="w", pady=10)
        row += 1
        
        # Factor Checkbox
        entries["factor"] = tk.IntVar()
        factor_check = tk.Checkbutton(form_frame, text="Factor", 
                                      variable=entries["factor"],
                                      bg="white", font=("Arial", 11))
        factor_check.grid(row=row, column=0, sticky="w", pady=10)
        row += 1
        
        # Factor Value (conditional)
        factor_label = tk.Label(form_frame, text="Factor Value:",
                                bg="white", fg=TEXT, font=("Arial", 11))
        entries["factor_value"] = tk.Entry(form_frame, width=40, font=("Arial", 10))
        factor_row = row
        row += 1
        
        def toggle_factor():
            if entries["factor"].get():
                factor_label.grid(row=factor_row, column=0, sticky="w", pady=10, padx=(0, 20))
                entries["factor_value"].grid(row=factor_row, column=1, sticky="w")
            else:
                factor_label.grid_forget()
                entries["factor_value"].grid_forget()
                entries["factor_value"].delete(0, tk.END)
        
        factor_check.configure(command=toggle_factor)
        
        # Standard Concentration
        add_label("Standard Concentration:", row)
        entries["std_conc"] = tk.Entry(form_frame, width=40, font=("Arial", 10))
        entries["std_conc"].grid(row=row, column=1, sticky="w")
        row += 1
        
        # Volume
        add_label("Volume (µL):", row)
        entries["volume"] = tk.Entry(form_frame, width=40, font=("Arial", 10))
        entries["volume"].grid(row=row, column=1, sticky="w")
        row += 1
        
        # Unit
        add_label("Unit:", row)
        entries["unit"] = ttk.Combobox(form_frame,
                                       values=["µg/l", "µg/ml", "µmol/l", "mmol/l",
                                               "mg/l", "mg/dl", "g/l", "g/dl",
                                               "g/ml", "ABS", "X10¹²/l"],
                                       width=37, state="readonly")
        entries["unit"].grid(row=row, column=1, sticky="w")
        
        # Load existing data if editing
        if edit_test_name:
            test_data = get_test_by_name(edit_test_name)
            if test_data:
                entries["name"].insert(0, test_data['name'])
                entries["name"].config(state='disabled')
                
                if test_data['method']: entries["method"].set(test_data['method'])
                if test_data['temp']: entries["temp"].set(test_data['temp'])
                if test_data['wave1']: entries["wave1"].set(test_data['wave1'])
                if test_data['wave2']: entries["wave2"].insert(0, str(test_data['wave2']))
                if test_data['decimal'] is not None: entries["decimal"].set(test_data['decimal'])
                if test_data['delay']: entries["delay"].insert(0, str(test_data['delay']))
                if test_data['measure_time']: entries["time"].insert(0, str(test_data['measure_time']))
                if test_data['qc']: entries["qc"].set(test_data['qc'])
                if test_data['low']: entries["low"].insert(0, str(test_data['low']))
                if test_data['high']: entries["high"].insert(0, str(test_data['high']))
                if test_data['blank']: entries["blank"].set(test_data['blank'])
                if test_data['factor']:
                    entries["factor"].set(test_data['factor'])
                    toggle_factor()
                if test_data['factor_value']: 
                    entries["factor_value"].insert(0, str(test_data['factor_value']))
                if test_data['std_conc']: entries["std_conc"].insert(0, str(test_data['std_conc']))
                if test_data['volume']: entries["volume"].insert(0, str(test_data['volume']))
                if test_data['unit']: entries["unit"].set(test_data['unit'])
                
                toggle_delay()
        
        def safe_int(value):
            try:
                return int(value) if value else None
            except:
                return None
        
        def safe_float(value):
            try:
                return float(value) if value else None
            except:
                return None
        
        def handle_save():
            name = entries["name"].get().strip()
            if not name:
                messagebox.showwarning("Validation", "Test Name is required!")
                return
            
            method = entries["method"].get() or None
            delay_val = safe_int(entries["delay"].get()) if method in ["EP", "Abs"] else None
            factor_val = safe_float(entries["factor_value"].get()) if entries["factor"].get() else None
            
            test_data = {
                'name': name,
                'method': method,
                'temp': safe_int(entries["temp"].get()),
                'wave1': safe_int(entries["wave1"].get()),
                'wave2': safe_int(entries["wave2"].get()),
                'decimal': safe_int(entries["decimal"].get()),
                'delay': delay_val,
                'measure_time': safe_int(entries["time"].get()),
                'iso': 100.0,  # Default ISO
                'shutter_speed': 1000,  # Default Shutter Speed
                'qc': entries["qc"].get(),
                'low': safe_float(entries["low"].get()),
                'high': safe_float(entries["high"].get()),
                'blank': entries["blank"].get(),
                'factor': entries["factor"].get(),
                'factor_value': factor_val,
                'std_conc': safe_float(entries["std_conc"].get()),
                'volume': safe_float(entries["volume"].get()),
                'unit': entries["unit"].get() or None
            }
            
            if edit_test_name:
                success, msg = update_test(edit_test_name, test_data)
            else:
                success, msg = save_test(test_data)
            
            if success:
                messagebox.showinfo("Success", msg)
                self.show_list_tests_page()
            else:
                messagebox.showerror("Error", msg)
        
        def handle_clear():
            for key, widget in entries.items():
                if isinstance(widget, tk.Entry):
                    widget.delete(0, tk.END)
                elif isinstance(widget, ttk.Combobox):
                    widget.set('')
                elif isinstance(widget, tk.IntVar):
                    widget.set(0)
            toggle_delay()
            toggle_factor()
        
        button_container = tk.Frame(scrollable_frame, bg="white")
        button_container.pack(pady=30)
        
        tk.Button(button_container, text="SAVE", width=14, bg=SUCCESS,
                  fg="white", font=("Arial", 12, "bold"),
                  command=handle_save).grid(row=0, column=0, padx=10)
        
        tk.Button(button_container, text="CLEAR", width=14, bg=WARNING,
                  fg="white", font=("Arial", 12, "bold"),
                  command=handle_clear).grid(row=0, column=1, padx=10)
        
        tk.Button(button_container, text="⬅ BACK", width=14, bg=BTN,
                  fg=TEXT, font=("Arial", 12, "bold"),
                  command=self.show_home_page).grid(row=0, column=2, padx=10)

    def show_list_tests_page(self):
        self.clear_window()
        
        tk.Label(self.root, text="LIST OF TESTS",
                 font=("Arial", 28, "bold"), bg=BG, fg=ACCENT).pack(pady=30)
        
        tests_container = tk.Frame(self.root, bg=BG)
        tests_container.pack(fill="both", expand=True, padx=50, pady=20)
        
        canvas = tk.Canvas(tests_container, bg=BG, highlightthickness=0)
        scrollbar = ttk.Scrollbar(tests_container, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg=BG)
        
        scrollable_frame.bind("<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        tests = get_all_tests()
        
        if not tests:
            tk.Label(scrollable_frame, text="No tests created yet!",
                     font=("Arial", 16), bg=BG, fg=TEXT).pack(pady=50)
        else:
            for test_name in tests:
                card = tk.Frame(scrollable_frame, bg=CARD, bd=2, relief="ridge")
                card.pack(fill="x", pady=8, padx=20)
                
                tk.Label(card, text=test_name, font=("Arial", 16, "bold"),
                         bg=CARD, fg=TEXT, anchor="w").pack(side="left", padx=20, pady=15)
                
                btn_frame = tk.Frame(card, bg=CARD)
                btn_frame.pack(side="right", padx=15, pady=10)
                
                tk.Button(btn_frame, text="EDIT", width=10, bg=WARNING, fg="white",
                          font=("Arial", 11, "bold"),
                          command=lambda t=test_name: self.show_create_test_page(t)).grid(
                          row=0, column=0, padx=5)
                
                tk.Button(btn_frame, text="DELETE", width=10, bg=DANGER, fg="white",
                          font=("Arial", 11, "bold"),
                          command=lambda t=test_name: self.delete_test(t)).grid(
                          row=0, column=1, padx=5)
        
        tk.Button(self.root, text="⬅ BACK", width=16, bg=BTN, fg=TEXT,
                  font=("Arial", 13, "bold"),
                  command=self.show_home_page).pack(pady=25)
    
    def delete_test(self, test_name):
        if messagebox.askyesno("Confirm", f"Delete test '{test_name}'?"):
            delete_test(test_name)
            messagebox.showinfo("Deleted", "Test deleted successfully!")
            self.show_list_tests_page()
    
    def show_calibration_page(self):
        from calibration_ui import show_calibration_page
        show_calibration_page(self)
    
    def show_test_panel_1(self):
        from test_panel_1 import show_test_panel_1
        show_test_panel_1(self)
    
    def show_test_panel_2(self):
        from test_panel_2 import show_test_panel_2
        show_test_panel_2(self)


def main():
    root = tk.Tk()
    app = LabTestingApp(root)
    root.mainloop()

if __name__ == "__main__":
    main()