"""
Example usage of the HR Analytics framework.

This script demonstrates how to use the HRAnalytics class
with your own data or with the sample data generator.
"""

from hr_analytics import HRAnalytics

def example_with_sample_data():
    """Example using the built-in sample data generator."""
    print("="*60)
    print("EXAMPLE 1: Using Sample Data")
    print("="*60)
    
    # Initialize and load sample data
    hr = HRAnalytics()
    hr.load_sample_data()
    
    # Preprocess
    hr.preprocess_data()
    
    # Apply a few key feature selection methods
    hr.correlation_matrix_selection(threshold=0.8)
    hr.anova_f_test_selection(k='all')
    hr.tree_based_feature_importance()
    
    # Build models
    hr.build_models(feature_set='consensus')
    
    # Generate report
    hr.generate_report()


def example_with_csv_file():
    """Example using a CSV file."""
    print("\n" + "="*60)
    print("EXAMPLE 2: Using CSV File")
    print("="*60)
    
    # Initialize with CSV file path
    # hr = HRAnalytics(data_path='path/to/your/hr_data.csv')
    # hr.preprocess_data()
    # ... rest of the analysis
    
    print("To use with CSV file, uncomment and modify the code above.")


def example_custom_analysis():
    """Example of custom analysis workflow."""
    print("\n" + "="*60)
    print("EXAMPLE 3: Custom Analysis Workflow")
    print("="*60)
    
    hr = HRAnalytics()
    hr.load_sample_data()
    hr.preprocess_data()
    
    # Apply only specific methods
    print("\nApplying only filter methods...")
    hr.correlation_matrix_selection(threshold=0.8)
    hr.mutual_information_selection(k=5)  # Select top 5 features
    
    # Use mutual information selected features
    hr.build_models(feature_set='mutual_information')
    
    print("\nAnalysis complete with custom workflow!")


if __name__ == "__main__":
    # Run example 1
    example_with_sample_data()
    
    # Uncomment to run other examples:
    # example_with_csv_file()
    # example_custom_analysis()

