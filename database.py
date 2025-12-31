import sqlite3
import json
from datetime import datetime

DB_FILE = "lab_system.db"

def init_database():
    """Initialize database with required tables"""
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    
    # Tests table with RGB, Absorbance, ISO, and Shutter Speed fields
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS tests(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT UNIQUE NOT NULL,
            method TEXT,
            temp INTEGER,
            wave1 INTEGER,
            wave2 INTEGER,
            decimal INTEGER,
            delay INTEGER,
            measure_time INTEGER,
            iso REAL DEFAULT 100.0,
            shutter_speed INTEGER DEFAULT 1000,
            qc INTEGER DEFAULT 0,
            low REAL,
            high REAL,
            blank INTEGER DEFAULT 0,
            factor INTEGER DEFAULT 0,
            factor_value REAL,
            std_conc REAL,
            volume REAL,
            unit TEXT,
            water_rgb TEXT,
            blank_rgb TEXT,
            blank_absorbance REAL,
            standard_rgb TEXT,
            standard_absorbance REAL,
            sample_rgb TEXT,
            sample_absorbance REAL,
            sample_concentration REAL,
            water_calibrated INTEGER DEFAULT 0,
            blank_calibrated INTEGER DEFAULT 0,
            standard_calibrated INTEGER DEFAULT 0,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    # Add ISO and shutter_speed columns if they don't exist (for existing databases)
    try:
        cursor.execute("ALTER TABLE tests ADD COLUMN iso REAL DEFAULT 100.0")
    except:
        pass
    
    try:
        cursor.execute("ALTER TABLE tests ADD COLUMN shutter_speed INTEGER DEFAULT 1000")
    except:
        pass
    
    # Results table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS results(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            panel_id TEXT NOT NULL,
            panel_name TEXT,
            tube_no INTEGER,
            test_name TEXT,
            patient_id TEXT,
            sample_type TEXT,
            result_value REAL,
            unit TEXT,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    conn.commit()
    conn.close()

def get_all_tests():
    """Fetch all test names"""
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("SELECT name FROM tests ORDER BY name COLLATE NOCASE")
    tests = [row[0] for row in cursor.fetchall()]
    conn.close()
    return tests

def get_test_by_name(test_name):
    """Get complete test details by name"""
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    
    # Get column names FIRST
    cursor.execute("PRAGMA table_info(tests)")
    columns = [col[1] for col in cursor.fetchall()]
    
    # Then get the data
    cursor.execute("SELECT * FROM tests WHERE name = ?", (test_name,))
    row = cursor.fetchone()
    conn.close()
    
    if not row:
        return None
    
    # Helper function to safely parse JSON or return default
    def safe_json_loads(value, default):
        if not value:
            return default
        try:
            if isinstance(value, str):
                return json.loads(value)
            else:
                return default
        except:
            return default
    
    # Create dict with column names
    row_dict = dict(zip(columns, row))
    
    return {
        'id': row_dict.get('id'),
        'name': row_dict.get('name'),
        'method': row_dict.get('method'),
        'temp': row_dict.get('temp'),
        'wave1': row_dict.get('wave1'),
        'wave2': row_dict.get('wave2'),
        'decimal': row_dict.get('decimal'),
        'delay': row_dict.get('delay'),
        'measure_time': row_dict.get('measure_time'),
        'iso': row_dict.get('iso', 100.0),
        'shutter_speed': row_dict.get('shutter_speed', 1000),
        'qc': row_dict.get('qc', 0),
        'low': row_dict.get('low'),
        'high': row_dict.get('high'),
        'blank': row_dict.get('blank', 0),
        'factor': row_dict.get('factor', 0),
        'factor_value': row_dict.get('factor_value'),
        'std_conc': row_dict.get('std_conc'),
        'volume': row_dict.get('volume'),
        'unit': row_dict.get('unit'),
        'water_rgb': safe_json_loads(row_dict.get('water_rgb'), [100, 100, 100]),
        'blank_rgb': safe_json_loads(row_dict.get('blank_rgb'), [100, 100, 100]),
        'blank_absorbance': row_dict.get('blank_absorbance', 0.02),
        'standard_rgb': safe_json_loads(row_dict.get('standard_rgb'), [100, 100, 100]),
        'standard_absorbance': row_dict.get('standard_absorbance', 0.02),
        'sample_rgb': safe_json_loads(row_dict.get('sample_rgb'), [100, 100, 100]),
        'sample_absorbance': row_dict.get('sample_absorbance', 0.02),
        'sample_concentration': row_dict.get('sample_concentration', 100.0),
        'water_calibrated': row_dict.get('water_calibrated', 0),
        'blank_calibrated': row_dict.get('blank_calibrated', 0),
        'standard_calibrated': row_dict.get('standard_calibrated', 0)
    }

def save_test(test_data):
    """Insert a new test with dummy calibration values"""
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    
    try:
        # Dummy RGB values [100, 100, 100]
        water_rgb = json.dumps([100, 100, 100])
        blank_rgb = json.dumps([100, 100, 100])
        standard_rgb = json.dumps([100, 100, 100])
        sample_rgb = json.dumps([100, 100, 100])
        
        cursor.execute("""
            INSERT INTO tests(name, method, temp, wave1, wave2, decimal, delay,
            measure_time, iso, shutter_speed, qc, low, high, blank, factor, factor_value, std_conc,
            volume, unit, water_rgb, blank_rgb, blank_absorbance, standard_rgb,
            standard_absorbance, sample_rgb, sample_absorbance, sample_concentration,
            water_calibrated, blank_calibrated, standard_calibrated)
            VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)
        """, (
            test_data['name'], test_data['method'], test_data['temp'],
            test_data['wave1'], test_data['wave2'], test_data['decimal'],
            test_data['delay'], test_data['measure_time'], 
            test_data.get('iso', 100.0), test_data.get('shutter_speed', 1000),
            test_data['qc'], test_data['low'], test_data['high'], test_data['blank'],
            test_data['factor'], test_data['factor_value'], test_data['std_conc'],
            test_data['volume'], test_data['unit'],
            water_rgb, blank_rgb, 0.02,
            standard_rgb, 0.02,
            sample_rgb, 0.02, 100.0,
            0, 0, 0
        ))
        conn.commit()
        conn.close()
        return True, "Test saved successfully!"
    except sqlite3.IntegrityError:
        conn.close()
        return False, "Test name already exists!"

def update_test(test_name, test_data):
    """Update existing test"""
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    
    cursor.execute("""
        UPDATE tests SET method=?, temp=?, wave1=?, wave2=?, decimal=?,
        delay=?, measure_time=?, iso=?, shutter_speed=?, qc=?, low=?, high=?, blank=?, factor=?,
        factor_value=?, std_conc=?, volume=?, unit=?
        WHERE name=?
    """, (
        test_data['method'], test_data['temp'], test_data['wave1'],
        test_data['wave2'], test_data['decimal'], test_data['delay'],
        test_data['measure_time'], test_data.get('iso', 100.0), 
        test_data.get('shutter_speed', 1000), test_data['qc'], test_data['low'],
        test_data['high'], test_data['blank'], test_data['factor'],
        test_data['factor_value'], test_data['std_conc'], test_data['volume'],
        test_data['unit'], test_name
    ))
    
    conn.commit()
    conn.close()
    return True, "Test updated successfully!"

def update_water_calibration(test_name, rgb_values):
    """Update water RGB calibration"""
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("""
        UPDATE tests SET water_rgb=?, water_calibrated=1 WHERE name=?
    """, (json.dumps(rgb_values), test_name))
    conn.commit()
    conn.close()

def update_blank_calibration(test_name, rgb_values, absorbance):
    """Update blank RGB and absorbance"""
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("""
        UPDATE tests SET blank_rgb=?, blank_absorbance=?, blank_calibrated=1 WHERE name=?
    """, (json.dumps(rgb_values), absorbance, test_name))
    conn.commit()
    conn.close()

def update_standard_calibration(test_name, rgb_values, absorbance):
    """Update standard RGB and absorbance"""
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("""
        UPDATE tests SET standard_rgb=?, standard_absorbance=?, standard_calibrated=1 WHERE name=?
    """, (json.dumps(rgb_values), absorbance, test_name))
    conn.commit()
    conn.close()

def check_calibration_status(test_name):
    """Check if water, blank, standard are calibrated"""
    test = get_test_by_name(test_name)
    if test:
        return {
            'water': bool(test.get('water_calibrated', 0)),
            'blank': bool(test.get('blank_calibrated', 0)),
            'standard': bool(test.get('standard_calibrated', 0))
        }
    return {'water': False, 'blank': False, 'standard': False}

def delete_test(test_name):
    """Delete a test"""
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("DELETE FROM tests WHERE name=?", (test_name,))
    conn.commit()
    conn.close()

def save_result(panel_id, panel_name, tube_no, test_name, patient_id, 
                sample_type, result_value, unit):
    """Save test result"""
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO results(panel_id, panel_name, tube_no, test_name, 
        patient_id, sample_type, result_value, unit)
        VALUES (?,?,?,?,?,?,?,?)
    """, (panel_id, panel_name, tube_no, test_name, patient_id, 
          sample_type, result_value, unit))
    conn.commit()
    conn.close()