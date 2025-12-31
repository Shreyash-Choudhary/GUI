import csv
import os
import time
import threading
from datetime import datetime

# Global test configuration
TEST_CONFIG = {
    'slot_numbers': [],
    'timings': [],
    'iso_list': [],
    'shutter_list': [],
    'awb_list': [],
    'current_slot_index': 0,
    'is_running': False,
    'callback': None
}


def load_test(slot_numbers, timings, iso_list, shutter_list, awb_list):
    """
    Load test configuration for sequential execution
    
    Args:
        slot_numbers: List of tube IDs [1, 2, 3, ...]
        timings: List of delay times from test configs
        iso_list: List of ISO values for each test
        shutter_list: List of shutter speeds for each test
        awb_list: List of AWB tuples for each test
    """
    TEST_CONFIG['slot_numbers'] = slot_numbers
    TEST_CONFIG['timings'] = timings
    TEST_CONFIG['iso_list'] = iso_list
    TEST_CONFIG['shutter_list'] = shutter_list
    TEST_CONFIG['awb_list'] = awb_list
    TEST_CONFIG['current_slot_index'] = 0
    TEST_CONFIG['is_running'] = False
    
    print(f"[TEST LOADED] {len(slot_numbers)} slots configured")
    for i, slot in enumerate(slot_numbers):
        print(f"  Slot {slot}: delay={timings[i]}s, ISO={iso_list[i]}, SS={shutter_list[i]}")


def start_test(callback=None):
    """
    Start sequential test execution in a separate thread
    
    Args:
        callback: Function to call when each slot completes
                 signature: callback(slot_number, rgb_values, timestamp)
    
    Returns:
        Thread object
    """
    TEST_CONFIG['callback'] = callback
    TEST_CONFIG['is_running'] = True
    TEST_CONFIG['current_slot_index'] = 0
    
    thread = threading.Thread(target=_run_sequential_test, daemon=True)
    thread.start()
    
    return thread


def _run_sequential_test():
    """
    Internal function to run tests sequentially
    Executes in separate thread
    """
    print("[SEQUENTIAL TEST] Starting...")
    
    slot_numbers = TEST_CONFIG['slot_numbers']
    timings = TEST_CONFIG['timings']
    iso_list = TEST_CONFIG['iso_list']
    shutter_list = TEST_CONFIG['shutter_list']
    callback = TEST_CONFIG['callback']
    
    for i in range(len(slot_numbers)):
        if not TEST_CONFIG['is_running']:
            print("[SEQUENTIAL TEST] Stopped by user")
            break
        
        slot_num = slot_numbers[i]
        delay_time = timings[i]
        iso = iso_list[i]
        shutter = shutter_list[i]
        
        print(f"\n[SLOT {slot_num}] Starting test...")
        print(f"  ISO: {iso}, Shutter: {shutter}, Delay: {delay_time}s")
        
        # Wait for delay time (if any)
        if delay_time > 0:
            print(f"  Waiting {delay_time} seconds...")
            time.sleep(delay_time)
        
        # Capture RGB from hardware
        # REPLACE THIS WITH ACTUAL HARDWARE INTEGRATION
        rgb_values = _capture_rgb_from_hardware(slot_num, iso, shutter)
        
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        print(f"  RGB captured: {rgb_values}")
        
        # Call callback if provided
        if callback:
            callback(slot_num, rgb_values, timestamp)
        
        TEST_CONFIG['current_slot_index'] = i + 1
    
    TEST_CONFIG['is_running'] = False
    print("\n[SEQUENTIAL TEST] Complete!")


def stop_test():
    """Stop the running test"""
    TEST_CONFIG['is_running'] = False


def _capture_rgb_from_hardware(slot_number, iso, shutter_speed):
    """
    REPLACE THIS WITH ACTUAL HARDWARE INTEGRATION
    
    This should interface with your camera/sensor hardware:
    - Move disc to slot position
    - Set ISO and shutter speed
    - Capture image
    - Extract RGB values
    - Return [R, G, B]
    """
    import random
    
    # Simulate hardware delay
    time.sleep(0.5)
    
    # Simulate RGB capture (REPLACE THIS)
    r = random.randint(85, 115)
    g = random.randint(85, 115)
    b = random.randint(85, 115)
    
    return [r, g, b]


# ============================================
# EXISTING FUNCTIONS (Keep for compatibility)
# ============================================

def capture_water_rgb():
    """
    Capture water RGB values at different ISO-SHUTTER SPEEDS
    and store in water_rgb.csv
    """
    rgb_data = []
    
    iso_speeds = [100, 200, 400, 800, 1600]
    
    for iso in iso_speeds:
        import random
        r = random.randint(95, 105)
        g = random.randint(95, 105)
        b = random.randint(95, 105)
        
        rgb_data.append({
            'iso_speed': iso,
            'r': r,
            'g': g,
            'b': b,
            'timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        })
    
    csv_file = "water_rgb.csv"
    with open(csv_file, 'w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=['iso_speed', 'r', 'g', 'b', 'timestamp'])
        writer.writeheader()
        writer.writerows(rgb_data)
    
    avg_r = sum(d['r'] for d in rgb_data) / len(rgb_data)
    avg_g = sum(d['g'] for d in rgb_data) / len(rgb_data)
    avg_b = sum(d['b'] for d in rgb_data) / len(rgb_data)
    
    return [int(avg_r), int(avg_g), int(avg_b)]


def capture_blank_rgb():
    """Capture blank RGB values"""
    import random
    return [random.randint(95, 105), random.randint(95, 105), random.randint(95, 105)]


def capture_standard_rgb():
    """Capture standard RGB values"""
    import random
    return [random.randint(90, 110), random.randint(90, 110), random.randint(90, 110)]


def capture_sample_rgb():
    """Capture sample RGB values"""
    import random
    return [random.randint(85, 115), random.randint(85, 115), random.randint(85, 115)]


def calculate_absorbance(sample_rgb, water_rgb, blank_rgb):
    """Calculate absorbance from RGB values"""
    import math
    
    sample_intensity = sum(sample_rgb) / 3
    water_intensity = sum(water_rgb) / 3
    
    if sample_intensity == 0:
        sample_intensity = 1
    
    try:
        absorbance = math.log10(water_intensity / sample_intensity)
    except:
        absorbance = 0.0
    
    return round(absorbance, 4)


def calculate_concentration(sample_absorbance, standard_absorbance, standard_concentration):
    """Calculate sample concentration using Beer-Lambert Law"""
    if standard_absorbance == 0:
        return 0.0
    
    concentration = (sample_absorbance / standard_absorbance) * standard_concentration
    return round(concentration, 2)