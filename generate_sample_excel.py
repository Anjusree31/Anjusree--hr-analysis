"""
Script to generate sample HR data in Excel format.

This script creates a sample HR dataset and exports it to Excel format
that can be used for testing the HR Analytics framework.

Usage:
    python generate_sample_excel.py [output_filename.xlsx]
"""

import sys
import os
from hr_analytics import HRAnalytics

def main():
    """Generate sample HR data and export to Excel."""
    
    # Get output filename from command line or use default
    if len(sys.argv) > 1:
        output_file = sys.argv[1]
    else:
        output_file = 'hr_sample_data.xlsx'
    
    print("="*60)
    print("HR Sample Data Generator")
    print("="*60)
    print(f"\nGenerating sample HR dataset...")
    print(f"Output file: {output_file}")
    print()
    
    # Initialize HR Analytics
    hr = HRAnalytics()
    
    # Generate sample data
    hr.load_sample_data()
    
    # Export to Excel
    hr.export_sample_data_to_excel(output_file)
    
    print("\n" + "="*60)
    print("Sample Excel file created successfully!")
    print("="*60)
    print(f"\nYou can now:")
    print(f"  1. Open '{output_file}' in Excel to review the data")
    print(f"  2. Modify the data if needed")
    print(f"  3. Use it with the HR Analytics framework:")
    print(f"     hr = HRAnalytics(data_path='{output_file}')")
    print(f"     hr.preprocess_data()")
    print(f"     # ... continue with analysis")
    print()

if __name__ == "__main__":
    main()

