"""
Streamlit Web Application for HR Analytics

This web application provides an interactive interface for:
- Uploading HR data (Excel/CSV)
- Running comprehensive feature selection analysis
- Viewing detailed results and visualizations
- Exploring model performance metrics
"""

import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import plotly.express as px
import plotly.graph_objects as go
from io import BytesIO
import warnings
warnings.filterwarnings('ignore')

from hr_analytics import HRAnalytics

# Page configuration
st.set_page_config(
    page_title="HR Analytics Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
    <style>
    .main-header {
        font-size: 3rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        padding: 1rem 0;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        margin: 0.5rem 0;
    }
    .stProgress > div > div > div > div {
        background-color: #1f77b4;
    }
    </style>
""", unsafe_allow_html=True)

# Initialize session state
if 'hr_analytics' not in st.session_state:
    st.session_state.hr_analytics = None
if 'analysis_complete' not in st.session_state:
    st.session_state.analysis_complete = False
if 'data_loaded' not in st.session_state:
    st.session_state.data_loaded = False

def main():
    """Main application function."""
    
    # Header
    st.markdown('<h1 class="main-header">📊 HR Analytics Dashboard</h1>', unsafe_allow_html=True)
    st.markdown("---")
    
    # Sidebar
    with st.sidebar:
        st.header("⚙️ Configuration")
        
        # Data source selection
        data_source = st.radio(
            "Data Source",
            ["Upload File", "Use Sample Data"],
            help="Choose to upload your own data or use sample data"
        )
        
        if data_source == "Upload File":
            uploaded_file = st.file_uploader(
                "Upload HR Data",
                type=['csv', 'xlsx', 'xls'],
                help="Upload Excel (.xlsx, .xls) or CSV file"
            )
            
            if uploaded_file is not None:
                try:
                    # Load data based on file type
                    if uploaded_file.name.endswith(('.xlsx', '.xls')):
                        df = pd.read_excel(uploaded_file)
                    else:
                        df = pd.read_csv(uploaded_file)
                    
                    st.session_state.hr_analytics = HRAnalytics(df=df)
                    st.session_state.data_loaded = True
                    st.success(f"✅ Data loaded: {len(df)} records, {len(df.columns)} columns")
                    
                    # Show data preview
                    with st.expander("📋 Data Preview"):
                        st.dataframe(df.head(10), use_container_width=True)
                        st.info(f"Shape: {df.shape[0]} rows × {df.shape[1]} columns")
                        
                except Exception as e:
                    st.error(f"Error loading file: {str(e)}")
                    st.session_state.data_loaded = False
        else:
            if st.button("Generate Sample Data", use_container_width=True):
                with st.spinner("Generating sample data..."):
                    hr = HRAnalytics()
                    hr.load_sample_data()
                    st.session_state.hr_analytics = hr
                    st.session_state.data_loaded = True
                    st.success(f"✅ Sample data generated: {len(hr.df)} records")
                    st.rerun()
        
        st.markdown("---")
        
        # Analysis options
        st.header("🔍 Analysis Options")
        
        run_correlation = st.checkbox("Correlation Matrix", value=True)
        run_chi_square = st.checkbox("Chi-Square Test", value=True)
        run_anova = st.checkbox("ANOVA F-Test", value=True)
        run_mutual_info = st.checkbox("Mutual Information", value=True)
        run_rfe = st.checkbox("Recursive Feature Elimination", value=True)
        run_lasso = st.checkbox("Lasso Regression", value=True)
        run_tree = st.checkbox("Tree-Based Importance", value=True)
        run_boruta = st.checkbox("Boruta Algorithm", value=False, 
                                 help="May not work on Python 3.13+")
        
        # Store in session state
        st.session_state.run_correlation = run_correlation
        st.session_state.run_chi_square = run_chi_square
        st.session_state.run_anova = run_anova
        st.session_state.run_mutual_info = run_mutual_info
        st.session_state.run_rfe = run_rfe
        st.session_state.run_lasso = run_lasso
        st.session_state.run_tree = run_tree
        st.session_state.run_boruta = run_boruta
        
        st.markdown("---")
        
        # Run analysis button
        if st.button("🚀 Run Complete Analysis", use_container_width=True, type="primary"):
            if st.session_state.data_loaded and st.session_state.hr_analytics is not None:
                run_analysis()
            else:
                st.error("Please load data first!")
        
        # Reset button
        if st.button("🔄 Reset Analysis", use_container_width=True):
            st.session_state.analysis_complete = False
            st.rerun()
    
    # Main content area
    if st.session_state.data_loaded and st.session_state.hr_analytics is not None:
        hr = st.session_state.hr_analytics
        
        if not st.session_state.analysis_complete:
            # Show data overview
            show_data_overview(hr)
        else:
            # Show complete analysis results
            show_analysis_results(hr)
    else:
        # Welcome screen
        show_welcome_screen()

def show_welcome_screen():
    """Display welcome screen with instructions."""
    col1, col2, col3 = st.columns([1, 2, 1])
    
    with col2:
        st.markdown("""
        ### 👋 Welcome to HR Analytics Dashboard
        
        This application provides comprehensive analysis of employee attrition data using
        advanced feature selection methods and predictive modeling.
        
        **To get started:**
        
        1. 📤 **Upload your HR data** (Excel or CSV) from the sidebar, or
        2. 🎲 **Generate sample data** to explore the features
        3. ⚙️ **Configure analysis options** in the sidebar
        4. 🚀 **Click "Run Complete Analysis"** to start
        
        **Features:**
        - 📊 Multiple feature selection methods
        - 🤖 Predictive modeling (Logistic Regression, Random Forest)
        - 📈 Interactive visualizations
        - 📋 Detailed analysis reports
        
        **Required Data Columns:**
        - `satisfaction_level`, `last_evaluation`, `number_project`
        - `average_montly_hours`, `time_spend_company`
        - `Work_accident`, `promotion_last_5years`
        - `department`, `salary`, `left` (target variable)
        """)

def show_data_overview(hr):
    """Display data overview before analysis."""
    st.header("📊 Data Overview")
    
    if hr.df is not None:
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Total Records", f"{len(hr.df):,}")
        with col2:
            st.metric("Features", len(hr.df.columns))
        with col3:
            if 'left' in hr.df.columns:
                attrition_rate = hr.df['left'].mean()
                st.metric("Attrition Rate", f"{attrition_rate:.2%}")
            else:
                st.metric("Target Column", "Not Found")
        with col4:
            missing = hr.df.isnull().sum().sum()
            st.metric("Missing Values", missing)
        
        # Data preview
        st.subheader("📋 Data Preview")
        st.dataframe(hr.df.head(20), use_container_width=True)
        
        # Data statistics
        st.subheader("📈 Data Statistics")
        st.dataframe(hr.df.describe(), use_container_width=True)
        
        # Column information
        st.subheader("ℹ️ Column Information")
        col_info = pd.DataFrame({
            'Column': hr.df.columns,
            'Data Type': hr.df.dtypes,
            'Non-Null Count': hr.df.count(),
            'Null Count': hr.df.isnull().sum(),
            'Unique Values': [hr.df[col].nunique() for col in hr.df.columns]
        })
        st.dataframe(col_info, use_container_width=True)
    else:
        st.warning("No data loaded. Please load data from the sidebar.")

def run_analysis():
    """Run the complete HR analytics pipeline."""
    hr = st.session_state.hr_analytics
    
    progress_bar = st.progress(0)
    status_text = st.empty()
    
    try:
        # Step 1: Preprocessing
        status_text.text("Step 1/8: Preprocessing data...")
        progress_bar.progress(12)
        hr.preprocess_data()
        
        # Get analysis options from session state
        run_correlation = st.session_state.get('run_correlation', True)
        run_chi_square = st.session_state.get('run_chi_square', True)
        run_anova = st.session_state.get('run_anova', True)
        run_mutual_info = st.session_state.get('run_mutual_info', True)
        run_rfe = st.session_state.get('run_rfe', True)
        run_lasso = st.session_state.get('run_lasso', True)
        run_tree = st.session_state.get('run_tree', True)
        run_boruta = st.session_state.get('run_boruta', False)
        
        # Step 2: Feature Selection Methods
        status_text.text("Step 2/8: Correlation Matrix Analysis...")
        progress_bar.progress(25)
        if run_correlation:
            hr.correlation_matrix_selection(threshold=0.8)
        
        status_text.text("Step 3/8: Chi-Square Test...")
        progress_bar.progress(37)
        if run_chi_square:
            hr.chi_square_selection(k='all')
        
        status_text.text("Step 4/8: ANOVA F-Test...")
        progress_bar.progress(50)
        if run_anova:
            hr.anova_f_test_selection(k='all')
        
        status_text.text("Step 5/8: Mutual Information...")
        progress_bar.progress(62)
        if run_mutual_info:
            hr.mutual_information_selection(k='all')
        
        status_text.text("Step 6/8: Recursive Feature Elimination...")
        progress_bar.progress(75)
        if run_rfe:
            hr.recursive_feature_elimination(n_features=8)
        
        status_text.text("Step 7/8: Lasso & Tree-Based Methods...")
        progress_bar.progress(87)
        if run_lasso:
            hr.lasso_feature_selection()
        if run_tree:
            hr.tree_based_feature_importance()
        
        if run_boruta:
            hr.boruta_feature_selection()
        
        # Step 8: Compare and Build Models
        status_text.text("Step 8/8: Comparing methods and building models...")
        progress_bar.progress(95)
        hr.compare_feature_selection_methods()
        hr.build_models(feature_set='consensus')
        
        progress_bar.progress(100)
        status_text.text("✅ Analysis complete!")
        
        st.session_state.analysis_complete = True
        st.session_state.hr_analytics = hr
        st.rerun()
        
    except Exception as e:
        st.error(f"Error during analysis: {str(e)}")
        st.exception(e)

def show_analysis_results(hr):
    """Display comprehensive analysis results."""
    
    # Overview metrics
    st.header("📊 Analysis Overview")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Total Samples", f"{len(hr.df):,}")
    with col2:
        st.metric("Features Analyzed", len(hr.feature_names))
    with col3:
        if hr.y is not None:
            st.metric("Attrition Rate", f"{hr.y.mean():.2%}")
    with col4:
        if 'consensus' in hr.selected_features:
            st.metric("Consensus Features", len(hr.selected_features['consensus']))
    
    st.markdown("---")
    
    # Feature Selection Results
    st.header("🔍 Feature Selection Results")
    
    # Feature selection comparison
    if hr.selected_features:
        tab1, tab2, tab3, tab4, tab5 = st.tabs(["📊 Method Comparison", "🎯 Selected Features", "📈 Feature Scores", "🤖 Model Performance", "👤 Employee-Level Analysis"])
        
        with tab1:
            st.subheader("Feature Selection Methods Comparison")
            
            # Create comparison dataframe
            all_features = set(hr.feature_names)
            comparison_data = []
            for method, features in hr.selected_features.items():
                for feature in all_features:
                    comparison_data.append({
                        'Feature': feature,
                        'Method': method.replace('_', ' ').title(),
                        'Selected': 1 if feature in features else 0
                    })
            
            comparison_df = pd.DataFrame(comparison_data)
            pivot_df = comparison_df.pivot(index='Feature', columns='Method', values='Selected').fillna(0)
            
            # Calculate consensus
            if 'consensus' not in pivot_df.columns:
                pivot_df['Consensus'] = pivot_df.sum(axis=1)
            pivot_df = pivot_df.sort_values('Consensus' if 'Consensus' in pivot_df.columns else pivot_df.columns[0], ascending=False)
            
            # Heatmap
            fig, ax = plt.subplots(figsize=(12, max(8, len(pivot_df) * 0.3)))
            sns.heatmap(pivot_df, annot=True, fmt='.0f', cmap='RdYlGn', 
                       cbar_kws={'label': 'Selected (1) / Not Selected (0)'},
                       ax=ax, linewidths=0.5)
            ax.set_title('Feature Selection Methods Comparison', fontsize=14, fontweight='bold')
            ax.set_xlabel('Feature Selection Method', fontsize=12)
            ax.set_ylabel('Feature', fontsize=12)
            plt.tight_layout()
            st.pyplot(fig)
            
            # Table
            st.dataframe(pivot_df, use_container_width=True)
        
        with tab2:
            st.subheader("Selected Features by Method")
            
            for method, features in hr.selected_features.items():
                with st.expander(f"{method.replace('_', ' ').title()} ({len(features)} features)"):
                    st.write(", ".join(features))
                    st.code(features)
            
            # Consensus features
            if 'consensus' in hr.selected_features:
                st.success(f"**Consensus Features** (selected by ≥50% methods): {', '.join(hr.selected_features['consensus'])}")
        
        with tab3:
            st.subheader("Feature Importance Scores")
            
            # Try to get scores from different methods
            if hasattr(hr, 'X_train_scaled'):
                from sklearn.feature_selection import f_classif, mutual_info_classif
                
                # ANOVA scores
                f_scores, _ = f_classif(hr.X_train_scaled, hr.y_train)
                mi_scores = mutual_info_classif(hr.X_train_scaled, hr.y_train)
                
                scores_df = pd.DataFrame({
                    'Feature': hr.feature_names,
                    'ANOVA F-Score': f_scores,
                    'Mutual Information': mi_scores
                }).sort_values('ANOVA F-Score', ascending=False)
                
                # Visualization
                fig = go.Figure()
                fig.add_trace(go.Bar(
                    y=scores_df['Feature'],
                    x=scores_df['ANOVA F-Score'],
                    name='ANOVA F-Score',
                    orientation='h'
                ))
                fig.update_layout(
                    title='Feature Importance Scores',
                    xaxis_title='Score',
                    yaxis_title='Feature',
                    height=max(400, len(scores_df) * 30)
                )
                st.plotly_chart(fig, use_container_width=True)
                
                st.dataframe(scores_df, use_container_width=True)
        
        with tab4:
            st.subheader("Model Performance Metrics")
            
            if hr.results:
                # Metrics comparison
                metrics_df = pd.DataFrame(hr.results).T
                metrics_df.index.name = 'Model'
                metrics_df = metrics_df.reset_index()
                
                # Visualization
                fig = go.Figure()
                for metric in ['accuracy', 'precision', 'recall', 'f1', 'roc_auc']:
                    if metric in metrics_df.columns:
                        fig.add_trace(go.Bar(
                            name=metric.replace('_', ' ').title(),
                            x=metrics_df['Model'].str.replace('_', ' ').str.title(),
                            y=metrics_df[metric]
                        ))
                
                fig.update_layout(
                    title='Model Performance Comparison',
                    xaxis_title='Model',
                    yaxis_title='Score',
                    barmode='group',
                    height=500
                )
                st.plotly_chart(fig, use_container_width=True)
                
                # Detailed metrics table
                st.dataframe(metrics_df, use_container_width=True)
                
                # Best model
                if 'roc_auc' in metrics_df.columns:
                    best_model = metrics_df.loc[metrics_df['roc_auc'].idxmax(), 'Model']
                    best_auc = metrics_df.loc[metrics_df['roc_auc'].idxmax(), 'roc_auc']
                    st.success(f"🏆 Best Model: **{best_model.replace('_', ' ').title()}** (ROC-AUC: {best_auc:.4f})")
        
        with tab5:
            st.subheader("👤 Employee-Level Attrition Risk Analysis")
            
            if hr.models and len(hr.models) > 0:
                # Generate employee predictions
                with st.spinner("Generating employee-level predictions..."):
                    try:
                        employee_predictions = hr.predict_employee_attrition_risk(use_all_data=True)
                        st.session_state.employee_predictions = employee_predictions
                    except Exception as e:
                        st.error(f"Error generating predictions: {str(e)}")
                        st.info("Make sure models are trained and feature selection is complete.")
                        employee_predictions = None
                
                if employee_predictions is not None and len(employee_predictions) > 0:
                    # Summary statistics
                    col1, col2, col3, col4 = st.columns(4)
                    
                    with col1:
                        high_risk = (employee_predictions['risk_level'] == 'High').sum()
                        st.metric("High Risk Employees", f"{high_risk:,}", 
                                 f"{(high_risk/len(employee_predictions)*100):.1f}%")
                    
                    with col2:
                        medium_risk = (employee_predictions['risk_level'] == 'Medium').sum()
                        st.metric("Medium Risk Employees", f"{medium_risk:,}",
                                 f"{(medium_risk/len(employee_predictions)*100):.1f}%")
                    
                    with col3:
                        low_risk = (employee_predictions['risk_level'] == 'Low').sum()
                        st.metric("Low Risk Employees", f"{low_risk:,}",
                                 f"{(low_risk/len(employee_predictions)*100):.1f}%")
                    
                    with col4:
                        avg_risk = employee_predictions['avg_attrition_risk'].mean()
                        st.metric("Average Risk Score", f"{avg_risk:.2%}")
                    
                    st.markdown("---")
                    
                    # Filters and search
                    col1, col2, col3 = st.columns(3)
                    
                    with col1:
                        risk_filter = st.multiselect(
                            "Filter by Risk Level",
                            options=['Low', 'Medium', 'High'],
                            default=['High', 'Medium']
                        )
                    
                    with col2:
                        dept_filter = st.multiselect(
                            "Filter by Department",
                            options=sorted(employee_predictions['department'].unique()) if 'department' in employee_predictions.columns else [],
                            default=[]
                        )
                    
                    with col3:
                        search_id = st.number_input(
                            "Search Employee ID",
                            min_value=1,
                            max_value=int(employee_predictions['employee_id'].max()) if 'employee_id' in employee_predictions.columns else 10000,
                            value=None,
                            step=1
                        )
                    
                    # Apply filters
                    filtered_df = employee_predictions.copy()
                    
                    if risk_filter:
                        filtered_df = filtered_df[filtered_df['risk_level'].isin(risk_filter)]
                    
                    if dept_filter and 'department' in filtered_df.columns:
                        filtered_df = filtered_df[filtered_df['department'].isin(dept_filter)]
                    
                    if search_id:
                        filtered_df = filtered_df[filtered_df['employee_id'] == search_id]
                    
                    # Sort by risk
                    filtered_df = filtered_df.sort_values('avg_attrition_risk', ascending=False)
                    
                    st.markdown("---")
                    
                    # Display employee table
                    st.subheader(f"📋 Employee Records ({len(filtered_df):,} employees)")
                    
                    # Select columns to display (prioritize new format, fallback to old)
                    display_cols = ['employee_id', 'avg_attrition_risk', 'risk_level', 'prediction']
                    
                    # Employee Info
                    if 'age' in filtered_df.columns:
                        display_cols.append('age')
                    if 'gender' in filtered_df.columns:
                        display_cols.append('gender')
                    if 'education' in filtered_df.columns:
                        display_cols.append('education')
                    
                    # Work & Performance
                    if 'department' in filtered_df.columns:
                        display_cols.append('department')
                    if 'salary' in filtered_df.columns:
                        display_cols.append('salary')
                    if 'experience_years' in filtered_df.columns:
                        display_cols.append('experience_years')
                    if 'performance_rating' in filtered_df.columns:
                        display_cols.append('performance_rating')
                    
                    # Engagement
                    if 'satisfaction_level' in filtered_df.columns:
                        display_cols.append('satisfaction_level')
                    if 'last_evaluation' in filtered_df.columns:
                        display_cols.append('last_evaluation')
                    
                    # Retention
                    if 'number_project' in filtered_df.columns:
                        display_cols.append('number_project')
                    hours_col = 'average_monthly_hours' if 'average_monthly_hours' in filtered_df.columns else 'average_montly_hours'
                    if hours_col in filtered_df.columns:
                        display_cols.append(hours_col)
                    tenure_col = 'time_spent_company' if 'time_spent_company' in filtered_df.columns else 'time_spend_company'
                    if tenure_col in filtered_df.columns:
                        display_cols.append(tenure_col)
                    
                    # Format the display dataframe
                    display_df = filtered_df[display_cols].copy()
                    display_df['avg_attrition_risk'] = display_df['avg_attrition_risk'].apply(lambda x: f"{x:.2%}")
                    
                    # Color code risk levels
                    def color_risk(val):
                        if val == 'High':
                            return 'background-color: #ffcccc'
                        elif val == 'Medium':
                            return 'background-color: #fff4cc'
                        else:
                            return 'background-color: #ccffcc'
                    
                    styled_df = display_df.style.applymap(color_risk, subset=['risk_level'])
                    st.dataframe(styled_df, use_container_width=True, height=400)
                    
                    # Individual employee details
                    st.markdown("---")
                    st.subheader("🔍 Individual Employee Analysis")
                    
                    selected_employee_id = st.selectbox(
                        "Select Employee ID for Detailed Analysis",
                        options=sorted(filtered_df['employee_id'].tolist()),
                        format_func=lambda x: f"Employee #{int(x)}"
                    )
                    
                    if selected_employee_id:
                        try:
                            insights = hr.get_employee_insights(selected_employee_id, employee_predictions)
                            
                            if 'error' not in insights:
                                col1, col2 = st.columns(2)
                                
                                with col1:
                                    st.markdown("### Risk Assessment")
                                    risk_score = insights['attrition_risk']
                                    risk_level = insights['risk_level']
                                    
                                    # Risk gauge
                                    fig = go.Figure(go.Indicator(
                                        mode = "gauge+number+delta",
                                        value = risk_score * 100,
                                        domain = {'x': [0, 1], 'y': [0, 1]},
                                        title = {'text': "Attrition Risk (%)"},
                                        delta = {'reference': 50},
                                        gauge = {
                                            'axis': {'range': [None, 100]},
                                            'bar': {'color': "darkblue"},
                                            'steps': [
                                                {'range': [0, 30], 'color': "lightgreen"},
                                                {'range': [30, 70], 'color': "yellow"},
                                                {'range': [70, 100], 'color': "red"}
                                            ],
                                            'threshold': {
                                                'line': {'color': "red", 'width': 4},
                                                'thickness': 0.75,
                                                'value': 70
                                            }
                                        }
                                    ))
                                    fig.update_layout(height=300)
                                    st.plotly_chart(fig, use_container_width=True)
                                    
                                    st.info(f"**Prediction**: {insights['prediction']}")
                                
                                with col2:
                                    st.markdown("### Key Factors")
                                    for factor, details in insights['factors'].items():
                                        st.write(f"**{factor.replace('_', ' ').title()}**: {details.get('value', 'N/A')}")
                                        st.caption(f"Status: {details.get('status', 'N/A')}")
                                
                                st.markdown("### 💡 Recommendations")
                                for i, rec in enumerate(insights['recommendations'], 1):
                                    st.write(f"{i}. {rec}")
                                
                                # Employee details table
                                emp_details = employee_predictions[employee_predictions['employee_id'] == selected_employee_id].iloc[0]
                                st.markdown("### 📊 Complete Employee Profile")
                                
                                # Create a nice display
                                detail_cols = [col for col in employee_predictions.columns 
                                             if col not in ['employee_id', 'lr_attrition_risk', 'rf_attrition_risk', 
                                                           'lr_prediction', 'rf_prediction', 'prediction', 'risk_level']]
                                
                                detail_df = pd.DataFrame({
                                    'Attribute': [col.replace('_', ' ').title() for col in detail_cols],
                                    'Value': [emp_details[col] for col in detail_cols]
                                })
                                
                                st.dataframe(detail_df, use_container_width=True, hide_index=True)
                            else:
                                st.error(insights['error'])
                        except Exception as e:
                            st.error(f"Error getting employee insights: {str(e)}")
                    
                    # Download employee predictions
                    st.markdown("---")
                    st.subheader("📥 Export Employee Predictions")
                    
                    csv = filtered_df.to_csv(index=False)
                    st.download_button(
                        label="📊 Download Employee Predictions (CSV)",
                        data=csv,
                        file_name="employee_attrition_predictions.csv",
                        mime="text/csv"
                    )
                    
                    # Risk distribution chart
                    st.markdown("---")
                    st.subheader("📈 Risk Distribution")
                    
                    risk_counts = employee_predictions['risk_level'].value_counts()
                    fig = px.pie(
                        values=risk_counts.values,
                        names=risk_counts.index,
                        title="Employee Risk Level Distribution",
                        color_discrete_map={'High': 'red', 'Medium': 'yellow', 'Low': 'green'}
                    )
                    st.plotly_chart(fig, use_container_width=True)
                    
            else:
                st.warning("⚠️ Models not trained yet. Please run the complete analysis first.")
                st.info("Click '🚀 Run Complete Analysis' in the sidebar to train models and enable employee-level predictions.")
    
    st.markdown("---")
    
    # Key Insights
    st.header("💡 Key Insights")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("📌 Most Important Features")
        if 'consensus' in hr.selected_features:
            consensus = hr.selected_features['consensus']
            for i, feature in enumerate(consensus, 1):
                st.write(f"{i}. **{feature.replace('_', ' ').title()}**")
        else:
            st.info("Run feature selection to see important features")
    
    with col2:
        st.subheader("📊 Dataset Statistics")
        if hr.y is not None:
            st.write(f"- **Total Samples**: {len(hr.df):,}")
            st.write(f"- **Attrition Rate**: {hr.y.mean():.2%}")
            st.write(f"- **Stayed**: {(hr.y == 0).sum():,} ({(hr.y == 0).mean():.2%})")
            st.write(f"- **Left**: {(hr.y == 1).sum():,} ({(hr.y == 1).mean():.2%})")
            st.write(f"- **Features**: {len(hr.feature_names)}")
    
    # Recommendations
    st.subheader("🎯 Recommendations")
    st.info("""
    Based on the analysis:
    - Focus on **satisfaction level** and **evaluation scores** for retention strategies
    - Monitor **workload** (projects and hours) to prevent burnout
    - Consider **tenure** and **promotion opportunities** for employee engagement
    - Use the consensus features for building predictive models
    """)
    
    # Download results
    st.markdown("---")
    st.header("📥 Download Results")
    
    col1, col2 = st.columns(2)
    
    with col1:
        if st.button("📊 Export Feature Selection Results"):
            results_df = pd.DataFrame({
                'Method': list(hr.selected_features.keys()),
                'Number of Features': [len(f) for f in hr.selected_features.values()],
                'Selected Features': [', '.join(f) for f in hr.selected_features.values()]
            })
            
            csv = results_df.to_csv(index=False)
            st.download_button(
                label="Download CSV",
                data=csv,
                file_name="feature_selection_results.csv",
                mime="text/csv"
            )
    
    with col2:
        if hr.results:
            if st.button("🤖 Export Model Performance"):
                metrics_df = pd.DataFrame(hr.results).T
                csv = metrics_df.to_csv()
                st.download_button(
                    label="Download CSV",
                    data=csv,
                    file_name="model_performance.csv",
                    mime="text/csv"
                )

if __name__ == "__main__":
    main()

