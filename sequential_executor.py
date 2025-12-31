"""
Sequential Test Executor Module
Provides shared execution pipeline for both calibration and sample testing
"""
import water_rgb
from database import (
    get_test_by_name, 
    check_calibration_status,
    update_blank_calibration,
    update_standard_calibration,
    save_result
)


class TestExecutor:
    """
    Manages sequential test execution with delay-based sorting
    """
    
    def __init__(self, panel_type='calibration'):
        """
        Args:
            panel_type: 'calibration' or 'sample'
        """
        self.panel_type = panel_type
        self.test_queue = []
        self.sorted_indices = []
        
    def prepare_tests(self, tubes_data):
        """
        Prepare and sort tests by delay time
        
        Args:
            tubes_data: List of dicts containing:
                - tube_no: Tube number
                - test_name: Test name
                - sample_type: 'Blank', 'Standard', or 'Sample'
                - patient_id: Patient ID (only for samples)
                - tube_widget: UI widget reference
        
        Returns:
            tuple: (success: bool, error_message: str or None)
        """
        self.test_queue = []
        
        # Validate and prepare each tube
        for tube_data in tubes_data:
            test_name = tube_data['test_name']
            sample_type = tube_data['sample_type']
            
            if not test_name or not sample_type:
                continue
            
            # Get test configuration
            test_info = get_test_by_name(test_name)
            if not test_info:
                return False, f"Test '{test_name}' not found in database"
            
            # Validate calibration requirements
            if self.panel_type == 'calibration':
                validation_result = self._validate_calibration_test(
                    test_name, sample_type, test_info
                )
                if not validation_result[0]:
                    return validation_result
            else:
                validation_result = self._validate_sample_test(
                    test_name, sample_type, test_info, tube_data
                )
                if not validation_result[0]:
                    return validation_result
            
            # Prepare test entry
            test_entry = {
                'tube_no': tube_data['tube_no'],
                'test_name': test_name,
                'sample_type': sample_type,
                'test_info': test_info,
                'tube_widget': tube_data['tube_widget'],
                'delay': test_info.get('delay', 0) or 0,
                'iso': test_info.get('iso', 100.0),
                'shutter_speed': test_info.get('shutter_speed', 1000),
                'patient_id': tube_data.get('patient_id', None),
                'panel_id': tube_data.get('panel_id', None),
                'panel_name': tube_data.get('panel_name', None)
            }
            
            self.test_queue.append(test_entry)
        
        if not self.test_queue:
            return False, "No valid tests to run"
        
        # Sort by delay time (ascending order)
        self.test_queue.sort(key=lambda x: x['delay'])
        
        return True, None
    
    def _validate_calibration_test(self, test_name, sample_type, test_info):
        """Validate calibration test requirements"""
        
        if sample_type not in ['Blank', 'Standard']:
            return False, f"Invalid sample type '{sample_type}' for calibration panel"
        
        calibration_status = check_calibration_status(test_name)
        
        # Check if already calibrated
        if sample_type == 'Blank' and calibration_status['blank']:
            return False, f"Test '{test_name}' Blank already calibrated"
        
        if sample_type == 'Standard':
            if calibration_status['standard']:
                return False, f"Test '{test_name}' Standard already calibrated"
            
            # Standard requires Blank to be done first
            if not calibration_status['blank']:
                return False, f"Test '{test_name}': Must run BLANK before STANDARD"
        
        # Check if test requires blank
        if sample_type == 'Blank' and not test_info.get('blank'):
            return False, f"Test '{test_name}' does not require blank calibration"
        
        # Check water calibration
        if not calibration_status['water']:
            return False, f"Test '{test_name}': Water calibration required. Run water calibration first."
        
        return True, None
    
    def _validate_sample_test(self, test_name, sample_type, test_info, tube_data):
        """Validate sample test requirements"""
        
        if sample_type != 'Sample':
            return False, f"Invalid sample type '{sample_type}' for sample panel"
        
        # Check patient ID
        if not tube_data.get('patient_id', '').strip():
            return False, "Patient ID is required for sample testing"
        
        # Check calibration status
        calibration_status = check_calibration_status(test_name)
        
        if not calibration_status['water']:
            return False, f"Test '{test_name}': Water calibration incomplete"
        
        if not calibration_status['blank']:
            return False, f"Test '{test_name}': Blank calibration incomplete"
        
        if not calibration_status['standard']:
            return False, f"Test '{test_name}': Standard calibration incomplete"
        
        return True, None
    
    def execute(self, callback):
        """
        Execute all tests sequentially
        
        Args:
            callback: Function(tube_no, test_name, sample_type, result_data, error)
                     Called when each test completes
        
        Returns:
            Thread object
        """
        if not self.test_queue:
            raise ValueError("No tests prepared. Call prepare_tests() first.")
        
        # Prepare data for water_rgb module
        slot_numbers = [entry['tube_no'] for entry in self.test_queue]
        timings = [entry['delay'] for entry in self.test_queue]
        iso_list = [entry['iso'] for entry in self.test_queue]
        shutter_list = [entry['shutter_speed'] for entry in self.test_queue]
        awb_list = [(3.49, 1.475)] * len(self.test_queue)
        
        # Load test configuration
        water_rgb.load_test(
            slot_numbers=slot_numbers,
            timings=timings,
            iso_list=iso_list,
            shutter_list=shutter_list,
            awb_list=awb_list
        )
        
        # Create callback wrapper
        def on_rgb_captured(slot_num, rgb_values, timestamp):
            """Handle RGB capture completion"""
            # Find test entry by slot number
            test_entry = None
            for entry in self.test_queue:
                if entry['tube_no'] == slot_num:
                    test_entry = entry
                    break
            
            if not test_entry:
                callback(slot_num, None, None, None, "Test configuration not found")
                return
            
            try:
                if self.panel_type == 'calibration':
                    result = self._process_calibration(test_entry, rgb_values, timestamp)
                else:
                    result = self._process_sample(test_entry, rgb_values, timestamp)
                
                callback(
                    test_entry['tube_no'],
                    test_entry['test_name'],
                    test_entry['sample_type'],
                    result,
                    None
                )
                
            except Exception as e:
                callback(
                    test_entry['tube_no'],
                    test_entry['test_name'],
                    test_entry['sample_type'],
                    None,
                    str(e)
                )
        
        # Start sequential execution
        return water_rgb.start_test(callback=on_rgb_captured)
    
    def _process_calibration(self, test_entry, rgb_values, timestamp):
        """Process calibration test result"""
        test_info = test_entry['test_info']
        sample_type = test_entry['sample_type']
        test_name = test_entry['test_name']
        
        water_rgb_vals = test_info['water_rgb']
        
        if sample_type == 'Blank':
            absorbance = water_rgb.calculate_absorbance(
                rgb_values, water_rgb_vals, water_rgb_vals
            )
            update_blank_calibration(test_name, rgb_values, absorbance)
            
            return {
                'type': 'blank',
                'absorbance': absorbance,
                'rgb': rgb_values,
                'timestamp': timestamp
            }
        
        elif sample_type == 'Standard':
            blank_rgb_vals = test_info['blank_rgb']
            absorbance = water_rgb.calculate_absorbance(
                rgb_values, water_rgb_vals, blank_rgb_vals
            )
            update_standard_calibration(test_name, rgb_values, absorbance)
            
            return {
                'type': 'standard',
                'absorbance': absorbance,
                'rgb': rgb_values,
                'timestamp': timestamp
            }
    
    def _process_sample(self, test_entry, rgb_values, timestamp):
        """Process sample test result"""
        test_info = test_entry['test_info']
        test_name = test_entry['test_name']
        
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
        
        # Save result to database
        save_result(
            panel_id=test_entry['panel_id'],
            panel_name=test_entry['panel_name'],
            tube_no=test_entry['tube_no'],
            test_name=test_name,
            patient_id=test_entry['patient_id'],
            sample_type='Sample',
            result_value=concentration,
            unit=unit
        )
        
        return {
            'type': 'sample',
            'concentration': concentration,
            'absorbance': sample_absorbance,
            'unit': unit,
            'rgb': rgb_values,
            'timestamp': timestamp
        }
    
    def get_execution_order(self):
        """
        Get the execution order of tubes
        
        Returns:
            List of tuples: [(tube_no, test_name, delay), ...]
        """
        return [
            (entry['tube_no'], entry['test_name'], entry['delay'])
            for entry in self.test_queue
        ]