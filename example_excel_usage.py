"""
Example: Using HR Analytics with Excel file upload.

This demonstrates how to:
1. Load an Excel file
2. Perform the complete analysis
"""

from hr_analytics import HRAnalytics

def analyze_excel_file(excel_path):
    """
    Perform complete HR analytics on an uploaded Excel file.
    
    Parameters:
    -----------
    excel_path : str
        Path to the Excel file (.xlsx or .xls)
    """
    print("="*60)
    print("HR Analytics with Excel File")
    print("="*60)
    
    # Initialize with Excel file
    print(f"\nLoading Excel file: {excel_path}")
    hr = HRAnalytics(data_path=excel_path)
    
    # Preprocess data
    hr.preprocess_data()
    
    # Apply feature selection methods
    print("\n" + "="*60)
    print("APPLYING FEATURE SELECTION METHODS")
    print("="*60)
    
    # Filter methods
    hr.correlation_matrix_selection(threshold=0.8)
    hr.anova_f_test_selection(k='all')
    hr.mutual_information_selection(k='all')
    
    # Wrapper methods
    hr.recursive_feature_elimination(n_features=8)
    
    # Embedded methods
    hr.lasso_feature_selection()
    hr.tree_based_feature_importance()
    
    # Boruta (if available)
    hr.boruta_feature_selection()
    
    # Compare methods
    hr.compare_feature_selection_methods()
    
    # Build models
    hr.build_models(feature_set='consensus')
    
    # Generate report
    hr.generate_report()
    
    print("\n" + "="*60)
    print("Analysis Complete!")
    print("="*60)
    print(f"\nCheck the generated visualizations:")
    print("  - correlation_matrix.png")
    print("  - anova_scores.png")
    print("  - mutual_information_scores.png")
    print("  - rfe_rankings.png")
    print("  - lasso_coefficients.png")
    print("  - tree_importance.png")
    print("  - feature_selection_comparison.png")
    print("  - model_comparison.png")
    print()


if __name__ == "__main__":
    # Example usage
    excel_file = 'hr_sample_data.xlsx'
    
    print("Example: Analyzing Excel file")
    print(f"File: {excel_file}")
    print("\nTo use your own Excel file, modify the 'excel_file' variable above.")
    print("Or call: analyze_excel_file('path/to/your/file.xlsx')")
    print()
    
    # Check if file exists
    import os
    if os.path.exists(excel_file):
        analyze_excel_file(excel_file)
    else:
        print(f"File '{excel_file}' not found.")
        print("First generate the sample Excel file:")
        print("  python generate_sample_excel.py")
        print()
        print("Or provide your own Excel file path.")

