# Advanced HR Analytics using Scikit-Learn Feature Selection

## Overview

Human Resource Analytics (HR Analytics) has emerged as a powerful data-driven approach enabling organizations to make informed decisions about employee performance, engagement, and retention. With the increasing availability of HR datasets, identifying meaningful patterns requires strong preprocessing, feature engineering, and scientifically proven feature selection techniques.

This project presents an advanced HR analytics framework using Python and Scikit-Learn to identify the most influential features affecting employee attrition.

## Features

### Multiple Feature Selection Approaches

1. **Filter Methods:**
   - **Correlation Matrix**: Removes highly correlated features to reduce redundancy
   - **Chi-Square Test**: Statistical test for independence between categorical features and target
   - **ANOVA F-test**: Tests for significant differences between groups
   - **Mutual Information**: Measures the amount of information shared between features and target

2. **Wrapper Methods:**
   - **Recursive Feature Elimination (RFE)**: Iteratively removes least important features

3. **Embedded Methods:**
   - **Lasso Regression**: Uses L1 regularization to perform feature selection
   - **Tree-Based Feature Importance**: Leverages Random Forest to identify important features

4. **Validation Method:**
   - **Boruta Algorithm**: Validates and confirms all relevant features using shadow features

### Predictive Models

- **Logistic Regression**: Linear model for binary classification
- **Random Forest**: Ensemble tree-based model for robust predictions

## Key Findings

Results show that factors such as:
- **Satisfaction level**: Strong predictor of employee retention
- **Last evaluation score**: Performance indicators correlate with attrition
- **Number of projects**: Workload balance affects retention
- **Monthly working hours**: Overwork leads to higher attrition
- **Tenure (time spent in company)**: Experience and company fit matter

## Installation

1. Clone this repository:
```bash
git clone <repository-url>
cd hr-analysis
```

2. Create a virtual environment (recommended, especially on macOS):
```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install required dependencies:
```bash
# On macOS/Linux, use pip3 if pip is not available
pip install -r requirements.txt
# or
pip3 install -r requirements.txt
```

**Note for macOS users:** If you get an "externally-managed-environment" error, use a virtual environment as shown above. The `boruta-py` package may not be available for Python 3.13+ yet, but the code will gracefully skip Boruta if it's not installed.

## Usage

### Generate Sample Excel File

First, create a sample Excel file for testing:

```bash
# Make sure virtual environment is activated
source venv/bin/activate

# Generate sample Excel file
python generate_sample_excel.py
# or specify custom filename
python generate_sample_excel.py my_hr_data.xlsx
```

This creates `hr_sample_data.xlsx` with 15,000 sample records that you can:
- Open in Excel to review/modify
- Upload for analysis
- Use as a template for your own data

### Option 1: Web Application (Recommended) 🌐

Launch an interactive web dashboard with a user-friendly interface:

```bash
# Make sure virtual environment is activated
source venv/bin/activate

# Option A: Use the launcher script
./run_web_app.sh

# Option B: Run directly
streamlit run app.py
```

The web application provides:
- 📤 **File Upload**: Upload Excel or CSV files directly
- 🎲 **Sample Data**: Generate sample data with one click
- ⚙️ **Configurable Analysis**: Choose which feature selection methods to run
- 📊 **Interactive Visualizations**: Explore results with interactive charts
- 📈 **Detailed Metrics**: View comprehensive analysis results
- 📥 **Export Results**: Download analysis results as CSV

The application will automatically open in your default web browser at `http://localhost:8501`

### Option 2: Run the Python Script

```bash
# Make sure virtual environment is activated
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Run the script (generates sample data automatically)
python hr_analytics.py
# or
python3 hr_analytics.py
```

This will:
- Generate a sample HR dataset (or load from CSV/Excel if provided)
- Apply all feature selection methods
- Build and evaluate predictive models
- Generate visualizations and reports

### Option 3: Analyze Your Excel File

```bash
# Make sure virtual environment is activated
source venv/bin/activate

# Analyze your Excel file
python example_excel_usage.py
```

Or in Python:
```python
from hr_analytics import HRAnalytics

# Load your Excel file
hr = HRAnalytics(data_path='your_hr_data.xlsx')

# Preprocess
hr.preprocess_data()

# Apply feature selection
hr.correlation_matrix_selection()
hr.anova_f_test_selection()
hr.tree_based_feature_importance()

# Build models
hr.build_models(feature_set='consensus')

# Generate report
hr.generate_report()
```

### Option 4: Use the Jupyter Notebook

```bash
# Make sure virtual environment is activated
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Launch Jupyter
jupyter notebook hr_analytics.ipynb
# or
jupyter lab hr_analytics.ipynb
```

The notebook provides an interactive environment for step-by-step analysis.

### Option 5: Use as a Library

```python
from hr_analytics import HRAnalytics

# Initialize with your data
hr = HRAnalytics(data_path='your_hr_data.csv')
# or
hr = HRAnalytics(df=your_dataframe)

# Load sample data if needed
hr.load_sample_data()

# Preprocess
hr.preprocess_data()

# Apply feature selection methods
hr.correlation_matrix_selection()
hr.anova_f_test_selection()
hr.tree_based_feature_importance()
# ... etc

# Build models
hr.build_models(feature_set='consensus')

# Generate report
hr.generate_report()
```

## Dataset Format

The expected HR dataset should contain the following columns:

### Employee Info
- `employee_id`: Unique employee identifier
- `age`: Employee age (years)
- `gender`: Gender (Male/Female/Other)
- `education`: Education level (High School/Bachelor/Master/PhD)
- `joining_date`: Date when employee joined (YYYY-MM-DD format)

### Work & Performance
- `department`: Department name (categorical)
- `salary`: Salary level (low/medium/high)
- `experience_years`: Years of work experience
- `performance_rating`: Performance rating (1-5 scale)

### Engagement
- `satisfaction_level`: Employee satisfaction score (0-1)
- `last_evaluation`: Last performance evaluation score (0-1)

### Retention
- `number_project`: Number of projects assigned
- `average_monthly_hours`: Average monthly working hours
- `time_spent_company`: Years at the company

### Target
- `attrition`: Target variable - whether employee left (1 = left, 0 = stayed)

**Note**: The system also supports the old format with `left` as target variable and `average_montly_hours`/`time_spend_company` for backward compatibility.

### Supported File Formats

- **Excel files**: `.xlsx`, `.xls` (recommended for easy editing)
- **CSV files**: `.csv`
- **Sample data**: Automatically generated if no file is provided

### Getting Started with Excel

1. **Generate sample Excel file:**
   ```bash
   python generate_sample_excel.py
   ```

2. **Open the file** (`hr_sample_data.xlsx`) in Excel to:
   - Review the data structure
   - Modify values if needed
   - Add your own data following the same format

3. **Upload and analyze:**
   ```python
   hr = HRAnalytics(data_path='hr_sample_data.xlsx')
   hr.preprocess_data()
   # ... continue with analysis
   ```

## Output

The analysis generates several outputs:

1. **Visualizations:**
   - `correlation_matrix.png`: Feature correlation heatmap
   - `chi_square_scores.png`: Chi-square test results
   - `anova_scores.png`: ANOVA F-test results
   - `mutual_information_scores.png`: Mutual information scores
   - `rfe_rankings.png`: RFE feature rankings
   - `lasso_coefficients.png`: Lasso regression coefficients
   - `tree_importance.png`: Random Forest feature importance
   - `boruta_rankings.png`: Boruta algorithm results
   - `feature_selection_comparison.png`: Comparison of all methods
   - `model_comparison.png`: Model performance comparison

2. **Console Output:**
   - Detailed results from each feature selection method
   - Model performance metrics
   - Comprehensive analysis report

## Project Structure

```
hr-analysis/
├── app.py                   # 🌐 Streamlit web application (NEW!)
├── hr_analytics.py          # Main analysis script
├── hr_analytics.ipynb       # Jupyter notebook version
├── generate_sample_excel.py # Script to generate sample Excel file
├── example_excel_usage.py   # Example: Using Excel files
├── example_usage.py         # General usage examples
├── run_web_app.sh           # Script to launch web application
├── requirements.txt         # Python dependencies
├── README.md               # This file
├── QUICK_START.md          # Quick start guide
├── setup.sh                # Setup script for easy installation
├── hr_sample_data.xlsx      # Sample Excel file (generated)
└── outputs/                # Generated visualizations (created at runtime)
```

## Methodology

### 1. Data Preprocessing
- Handle missing values
- Encode categorical variables
- Scale numerical features
- Train-test split (80-20)

### 2. Feature Selection
Multiple methods are applied independently to identify important features:
- Each method provides its own ranking/selection
- Results are compared to find consensus features
- Features selected by majority of methods are considered most reliable

### 3. Model Building
- Models are trained on consensus feature set
- Performance evaluated using multiple metrics:
  - Accuracy
  - Precision
  - Recall
  - F1-Score
  - ROC-AUC

### 4. Validation
- Cross-validation for hyperparameter tuning
- Independent test set for final evaluation
- Comprehensive performance metrics

## Dependencies

- **numpy**: Numerical computations
- **pandas**: Data manipulation
- **scikit-learn**: Machine learning algorithms and feature selection
- **matplotlib**: Plotting
- **seaborn**: Statistical visualizations
- **scipy**: Statistical tests
- **streamlit**: Web application framework
- **plotly**: Interactive visualizations
- **openpyxl**: Excel file support
- **boruta-py**: Boruta feature selection algorithm (optional, Python <3.13)
- **jupyter**: Interactive notebook environment

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## License

This project is open source and available under the MIT License.

## References

1. Scikit-Learn Documentation: https://scikit-learn.org/
2. Boruta Algorithm: Kursa, M. B., & Rudnicki, W. R. (2010). Feature Selection with the Boruta Package. Journal of Statistical Software, 36(11), 1-13.
3. Feature Selection Methods: Guyon, I., & Elisseeff, A. (2003). An introduction to variable and feature selection. Journal of machine learning research, 3(Mar), 1157-1182.

## Contact

For questions or issues, please open an issue on GitHub.

