# Quick Start Guide - Excel File Workflow

## Step 1: Generate Sample Excel File

```bash
# Activate virtual environment
source venv/bin/activate

# Generate sample Excel file
python generate_sample_excel.py
```

This creates `hr_sample_data.xlsx` with 15,000 sample records.

## Step 2: Review/Edit in Excel (Optional)

Open `hr_sample_data.xlsx` in Excel to:
- Review the data structure
- Modify values
- Add your own data (following the same column format)

## Step 3: Upload and Analyze

### Option A: Using Python Script

```python
from hr_analytics import HRAnalytics

# Load your Excel file
hr = HRAnalytics(data_path='hr_sample_data.xlsx')

# Preprocess
hr.preprocess_data()

# Apply feature selection methods
hr.correlation_matrix_selection(threshold=0.8)
hr.anova_f_test_selection(k='all')
hr.mutual_information_selection(k='all')
hr.recursive_feature_elimination(n_features=8)
hr.lasso_feature_selection()
hr.tree_based_feature_importance()
hr.boruta_feature_selection()  # Optional, may not work on Python 3.13+

# Compare methods
hr.compare_feature_selection_methods()

# Build models
hr.build_models(feature_set='consensus')

# Generate report
hr.generate_report()
```

### Option B: Using Example Script

```bash
python example_excel_usage.py
```

## Step 4: Review Results

Check the generated visualizations:
- `correlation_matrix.png` - Feature correlations
- `anova_scores.png` - ANOVA F-test results
- `mutual_information_scores.png` - Mutual information scores
- `rfe_rankings.png` - Recursive Feature Elimination rankings
- `lasso_coefficients.png` - Lasso regression coefficients
- `tree_importance.png` - Random Forest feature importance
- `feature_selection_comparison.png` - Comparison of all methods
- `model_comparison.png` - Model performance comparison

## Supported File Formats

- ✅ **Excel**: `.xlsx`, `.xls` (recommended)
- ✅ **CSV**: `.csv`
- ✅ **Auto-generated**: Sample data if no file provided

## Required Columns

Your Excel/CSV file must contain these columns:

1. `satisfaction_level` - Employee satisfaction (0-1)
2. `last_evaluation` - Last evaluation score (0-1)
3. `number_project` - Number of projects
4. `average_montly_hours` - Average monthly hours
5. `time_spend_company` - Years at company
6. `Work_accident` - Work accident (0/1)
7. `promotion_last_5years` - Promotion in last 5 years (0/1)
8. `department` - Department name (text)
9. `salary` - Salary level (low/medium/high)
10. `left` - Target variable: Did employee leave? (0/1)

## Troubleshooting

**Issue**: "Could not read file"
- **Solution**: Make sure the file path is correct and the file exists
- Check that the file is not open in Excel (close it first)

**Issue**: "Target variable 'left' not found"
- **Solution**: Make sure your Excel file has a column named exactly `left` (case-sensitive)

**Issue**: "Feature names don't match"
- **Solution**: Check that all required columns are present and spelled correctly

## Next Steps

- Customize feature selection methods
- Try different model parameters
- Add your own data following the same format
- Explore the Jupyter notebook for interactive analysis

