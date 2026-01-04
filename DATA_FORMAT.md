# HR Analytics Data Format Guide

## New Data Format Structure

The HR Analytics system now supports a comprehensive data format organized by categories:

### 📋 Employee Info
| Column | Type | Description | Example |
|--------|------|-------------|---------|
| `employee_id` | Integer | Unique employee identifier | 1, 2, 3... |
| `age` | Integer | Employee age in years | 28, 35, 42 |
| `gender` | String | Gender (Male/Female/Other) | Male, Female, Other |
| `education` | String | Education level | High School, Bachelor, Master, PhD |
| `joining_date` | Date | Date when employee joined | 2020-01-15 |

### 💼 Work & Performance
| Column | Type | Description | Example |
|--------|------|-------------|---------|
| `department` | String | Department name | Sales, IT, HR, Management |
| `salary` | String | Salary level | low, medium, high |
| `experience_years` | Float | Years of work experience | 2.5, 5.0, 10.3 |
| `performance_rating` | Integer | Performance rating (1-5) | 1, 2, 3, 4, 5 |

### 📊 Engagement
| Column | Type | Description | Example |
|--------|------|-------------|---------|
| `satisfaction_level` | Float | Employee satisfaction (0-1) | 0.65, 0.82, 0.45 |
| `last_evaluation` | Float | Last evaluation score (0-1) | 0.70, 0.88, 0.55 |

### 🔄 Retention
| Column | Type | Description | Example |
|--------|------|-------------|---------|
| `number_project` | Integer | Number of projects assigned | 2, 3, 4, 5, 6, 7 |
| `average_monthly_hours` | Integer | Average monthly working hours | 150, 200, 250, 300 |
| `time_spent_company` | Integer | Years at the company | 1, 2, 3, 4, 5, 6, 7, 8, 9, 10 |

### 🎯 Target Variable
| Column | Type | Description | Example |
|--------|------|-------------|---------|
| `attrition` | Integer | Whether employee left (1=left, 0=stayed) | 0, 1 |

## Sample Data Generation

Generate sample data with the new format:

```bash
python generate_sample_excel.py hr_sample_data_new.xlsx
```

This creates an Excel file with 15,000 sample records following the new structure.

## Data Requirements

### Required Columns
- **Target**: `attrition` (or `left` for backward compatibility)
- **Core Features**: At minimum, include engagement and retention metrics

### Optional Columns
- Employee Info columns enhance analysis but are optional
- Work & Performance columns provide additional insights

### Data Types
- **Dates**: Use YYYY-MM-DD format for `joining_date`
- **Categorical**: Use consistent values (e.g., salary: "low", "medium", "high")
- **Numeric**: Use appropriate ranges (e.g., satisfaction: 0.0 to 1.0)

## Backward Compatibility

The system still supports the old format:
- `left` instead of `attrition`
- `average_montly_hours` instead of `average_monthly_hours`
- `time_spend_company` instead of `time_spent_company`

## Feature Engineering

The system automatically:
- Converts `joining_date` to `years_since_joining` feature
- Encodes categorical variables (gender, education, department, salary)
- Handles missing values
- Scales numerical features

## Example Usage

```python
from hr_analytics import HRAnalytics

# Load data with new format
hr = HRAnalytics(data_path='hr_sample_data_new.xlsx')

# Or generate sample data
hr = HRAnalytics()
hr.load_sample_data()  # Uses new format

# Preprocess
hr.preprocess_data()

# Run analysis
hr.correlation_matrix_selection()
hr.anova_f_test_selection()
hr.build_models()

# Get employee-level predictions
predictions = hr.predict_employee_attrition_risk(use_all_data=True)
```

## Column Categories in Analysis

The system organizes analysis by category:

1. **Employee Info**: Demographics and background
2. **Work & Performance**: Job-related metrics
3. **Engagement**: Satisfaction and evaluation scores
4. **Retention**: Workload and tenure indicators

This categorization helps in:
- Understanding which factors drive attrition
- Creating targeted retention strategies
- Identifying at-risk employee segments

