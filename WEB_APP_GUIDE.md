# HR Analytics Web Application Guide

## 🌐 Overview

The HR Analytics Web Application provides an interactive, user-friendly interface for analyzing employee attrition data. It runs in your web browser and offers comprehensive analysis capabilities with beautiful visualizations.

## 🚀 Quick Start

### Launch the Application

```bash
# Activate virtual environment
source venv/bin/activate

# Launch web app (choose one method)
./run_web_app.sh
# OR
streamlit run app.py
```

The application will automatically open in your default web browser at:
**http://localhost:8501**

## 📋 Features

### 1. Data Upload
- **Upload Excel/CSV files**: Drag and drop or browse to upload your HR data
- **Generate Sample Data**: Create sample data with one click for testing
- **Data Preview**: View your data before analysis

### 2. Configurable Analysis
Choose which feature selection methods to run:
- ✅ Correlation Matrix
- ✅ Chi-Square Test
- ✅ ANOVA F-Test
- ✅ Mutual Information
- ✅ Recursive Feature Elimination (RFE)
- ✅ Lasso Regression
- ✅ Tree-Based Feature Importance
- ⚠️ Boruta Algorithm (may not work on Python 3.13+)

### 3. Comprehensive Results Dashboard

#### Analysis Overview
- Total samples and features
- Attrition rate statistics
- Key metrics at a glance

#### Feature Selection Results
- **Method Comparison**: Interactive heatmap showing which features were selected by each method
- **Selected Features**: Detailed list of features selected by each method
- **Feature Scores**: Visualizations of feature importance scores
- **Model Performance**: Comparison of Logistic Regression vs Random Forest

#### Key Insights
- Most important features (consensus)
- Dataset statistics
- Actionable recommendations

#### Export Capabilities
- Download feature selection results as CSV
- Download model performance metrics as CSV

## 📊 Using the Web Application

### Step 1: Load Data

**Option A: Upload Your File**
1. Click "Upload File" in the sidebar
2. Click "Browse files" or drag and drop your Excel/CSV file
3. Wait for the file to load (you'll see a success message)
4. Review the data preview

**Option B: Generate Sample Data**
1. Click "Use Sample Data" in the sidebar
2. Click "Generate Sample Data" button
3. Sample data will be created automatically

### Step 2: Configure Analysis

In the sidebar, check/uncheck the feature selection methods you want to run:
- All methods are selected by default
- You can customize which methods to use
- Boruta is optional (may not work on Python 3.13+)

### Step 3: Run Analysis

1. Click the **"🚀 Run Complete Analysis"** button
2. Watch the progress bar as analysis runs
3. Results will appear automatically when complete

### Step 4: Explore Results

Navigate through the tabs to explore:
- **Method Comparison**: See which features were selected
- **Selected Features**: View detailed feature lists
- **Feature Scores**: Interactive charts of importance scores
- **Model Performance**: Compare model metrics

### Step 5: Export Results

Click the download buttons to export:
- Feature selection results
- Model performance metrics

## 🎨 Interface Overview

### Sidebar
- **Data Source**: Choose upload or sample data
- **Analysis Options**: Configure which methods to run
- **Run Button**: Start the analysis
- **Reset Button**: Clear results and start over

### Main Area
- **Data Overview**: Before analysis, shows data statistics
- **Analysis Results**: After analysis, shows comprehensive results
- **Interactive Visualizations**: Plotly charts you can zoom and explore
- **Detailed Tables**: All results in tabular format

## 💡 Tips

1. **First Time Users**: Start with "Generate Sample Data" to explore features
2. **Large Datasets**: The analysis may take a few minutes for large files
3. **Customization**: Uncheck methods you don't need to speed up analysis
4. **Export**: Use the download buttons to save results for reports
5. **Reset**: Use the reset button to run analysis with different options

## 🔧 Troubleshooting

### Application Won't Start
- Make sure virtual environment is activated: `source venv/bin/activate`
- Check that Streamlit is installed: `pip install streamlit`
- Try: `streamlit run app.py --server.port 8501`

### File Upload Fails
- Check file format (Excel .xlsx/.xls or CSV)
- Ensure file has required columns (see README)
- Check file size (very large files may take time)

### Analysis Errors
- Verify your data has the required columns
- Check that the 'left' column exists (target variable)
- Ensure data types are correct

### Browser Issues
- The app opens automatically, but you can manually visit: http://localhost:8501
- If port 8501 is busy, Streamlit will use the next available port
- Check the terminal for the actual URL

## 📱 Accessing from Other Devices

To access the web app from other devices on your network:

1. Find your computer's IP address:
   ```bash
   # macOS/Linux
   ifconfig | grep "inet "
   
   # Or check in System Preferences > Network
   ```

2. Run Streamlit with network access:
   ```bash
   streamlit run app.py --server.address 0.0.0.0
   ```

3. Access from other device:
   ```
   http://YOUR_IP_ADDRESS:8501
   ```

## 🎯 Next Steps

After exploring the web application:
- Try uploading your own HR data
- Experiment with different feature selection methods
- Export results for presentations
- Explore the Jupyter notebook for deeper analysis
- Review the Python scripts for customization

## 📚 Related Documentation

- **README.md**: Complete project documentation
- **QUICK_START.md**: Quick reference guide
- **example_excel_usage.py**: Python code examples

---

**Enjoy analyzing your HR data! 📊**

