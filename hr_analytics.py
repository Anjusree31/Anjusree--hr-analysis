"""
Advanced HR Analytics using Scikit-Learn Feature Selection
===========================================================

This module implements comprehensive feature selection methods and predictive
models for employee attrition analysis.

Author: HR Analytics Team
Date: 2024
"""

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.feature_selection import (
    SelectKBest, f_classif, chi2, mutual_info_classif,
    RFE, SelectFromModel
)
from sklearn.linear_model import LogisticRegression, LogisticRegressionCV
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    classification_report, confusion_matrix, roc_auc_score,
    accuracy_score, precision_score, recall_score, f1_score
)
from scipy.stats import chi2_contingency
import warnings
warnings.filterwarnings('ignore')

# Set style for better visualizations
sns.set_style("whitegrid")
plt.rcParams['figure.figsize'] = (12, 8)


class HRAnalytics:
    """
    Advanced HR Analytics class implementing multiple feature selection
    methods and predictive modeling for employee attrition.
    """
    
    def __init__(self, data_path=None, df=None):
        """
        Initialize HR Analytics object.
        
        Parameters:
        -----------
        data_path : str, optional
            Path to CSV or Excel file (.csv, .xlsx, .xls) containing HR data
        df : pandas.DataFrame, optional
            Pre-loaded DataFrame with HR data
        """
        if df is not None:
            self.df = df.copy()
        elif data_path:
            # Detect file type and load accordingly
            if data_path.lower().endswith(('.xlsx', '.xls')):
                self.df = pd.read_excel(data_path)
                print(f"Loaded Excel file: {data_path}")
            elif data_path.lower().endswith('.csv'):
                self.df = pd.read_csv(data_path)
                print(f"Loaded CSV file: {data_path}")
            else:
                # Try to auto-detect by reading as CSV first
                try:
                    self.df = pd.read_csv(data_path)
                    print(f"Loaded file as CSV: {data_path}")
                except:
                    try:
                        self.df = pd.read_excel(data_path)
                        print(f"Loaded file as Excel: {data_path}")
                    except Exception as e:
                        raise ValueError(f"Could not read file {data_path}. Supported formats: CSV, Excel (.xlsx, .xls). Error: {e}")
        else:
            # Allow empty initialization if load_sample_data() will be called
            self.df = None
        
        self.X = None
        self.y = None
        self.X_train = None
        self.X_test = None
        self.y_train = None
        self.y_test = None
        self.scaler = StandardScaler()
        self.label_encoders = {}
        self.feature_names = None
        self.selected_features = {}
        self.models = {}
        self.results = {}
        self.feature_indices = None  # Store feature indices for predictions
        self.selected_feature_set = None  # Store which feature set was used
        
    def load_sample_data(self):
        """
        Generate sample HR dataset if no data is provided.
        This creates a realistic HR dataset with the new column structure.
        """
        np.random.seed(42)
        n_samples = 15000
        
        # Generate dates for joining_date (last 10 years)
        start_date = pd.Timestamp('2014-01-01')
        end_date = pd.Timestamp('2024-12-31')
        date_range = (end_date - start_date).days
        random_days = np.random.randint(0, date_range, n_samples)
        joining_dates = [start_date + pd.Timedelta(days=int(d)) for d in random_days]
        
        # Generate synthetic HR data with new structure
        data = {
            # Employee Info
            'employee_id': range(1, n_samples + 1),
            'age': np.random.normal(35, 8, n_samples).clip(22, 65).astype(int),
            'gender': np.random.choice(['Male', 'Female', 'Other'], n_samples, p=[0.52, 0.45, 0.03]),
            'education': np.random.choice(['High School', 'Bachelor', 'Master', 'PhD'], 
                                        n_samples, p=[0.15, 0.50, 0.30, 0.05]),
            'joining_date': joining_dates,
            
            # Work & Performance
            'department': np.random.choice(['Sales', 'Technical', 'Support', 'IT', 'Product Management', 
                                           'Marketing', 'R&D', 'Accounting', 'HR', 'Management'], 
                                          n_samples),
            'salary': np.random.choice(['low', 'medium', 'high'], n_samples, p=[0.48, 0.43, 0.09]),
            'experience_years': np.random.normal(5, 3, n_samples).clip(0, 20),
            'performance_rating': np.random.choice([1, 2, 3, 4, 5], n_samples, p=[0.05, 0.15, 0.30, 0.35, 0.15]),
            
            # Engagement
            'satisfaction_level': np.random.beta(2, 5, n_samples),
            'last_evaluation': np.random.beta(3, 3, n_samples),
            
            # Retention
            'number_project': np.random.choice([2, 3, 4, 5, 6, 7], n_samples, p=[0.05, 0.15, 0.25, 0.25, 0.20, 0.10]),
            'average_monthly_hours': np.random.normal(200, 50, n_samples).clip(96, 310),
            'time_spent_company': np.random.choice([1, 2, 3, 4, 5, 6, 7, 8, 9, 10], 
                                                   n_samples, p=[0.10, 0.15, 0.20, 0.20, 0.15, 0.10, 0.05, 0.03, 0.01, 0.01])
        }
        
        self.df = pd.DataFrame(data)
        
        # Calculate time_spent_company from joining_date if needed (for consistency)
        current_date = pd.Timestamp('2024-12-31')
        calculated_tenure = ((current_date - pd.to_datetime(self.df['joining_date'])).dt.days / 365.25).clip(0, 15)
        # Use a weighted average of generated and calculated tenure
        self.df['time_spent_company'] = (0.7 * self.df['time_spent_company'] + 0.3 * calculated_tenure).round().astype(int)
        
        # Create target variable (attrition) based on realistic relationships
        attrition_prob = (
            0.25 * (1 - self.df['satisfaction_level']) +
            0.20 * (1 - self.df['last_evaluation']) +
            0.15 * (self.df['number_project'] > 5).astype(int) +
            0.15 * (self.df['average_monthly_hours'] > 250).astype(int) +
            0.10 * (self.df['time_spent_company'] > 6).astype(int) +
            0.05 * (self.df['performance_rating'] < 3).astype(int) +
            0.05 * (self.df['salary'] == 'low').astype(int) +
            0.05 * (self.df['age'] < 25).astype(int) * 0.3 +  # Younger employees more likely to leave
            np.random.normal(0, 0.1, n_samples)
        )
        self.df['attrition'] = (attrition_prob > 0.5).astype(int)
        
        print(f"Sample dataset created with {len(self.df)} records")
        print(f"Attrition rate: {self.df['attrition'].mean():.2%}")
        print(f"Columns: {', '.join(self.df.columns.tolist())}")
    
    def export_sample_data_to_excel(self, filename='hr_sample_data.xlsx'):
        """
        Export sample data to Excel format.
        
        Parameters:
        -----------
        filename : str
            Output Excel filename
        """
        if self.df is None:
            print("No data available. Generating sample data first...")
            self.load_sample_data()
        
        # Export to Excel
        self.df.to_excel(filename, index=False, engine='openpyxl')
        print(f"\nSample data exported to: {filename}")
        print(f"File contains {len(self.df)} records with {len(self.df.columns)} columns")
        print(f"Columns: {', '.join(self.df.columns.tolist())}")
        return filename
        
    def preprocess_data(self):
        """
        Preprocess the HR dataset: handle missing values, encode categorical
        variables, and prepare features and target.
        """
        print("\n" + "="*60)
        print("DATA PREPROCESSING")
        print("="*60)
        
        # Handle missing values
        if self.df.isnull().sum().sum() > 0:
            print("Handling missing values...")
            self.df = self.df.fillna(self.df.mode().iloc[0])
        
        # Encode categorical variables
        categorical_cols = self.df.select_dtypes(include=['object']).columns
        
        for col in categorical_cols:
            if col != 'left':  # Skip target variable
                le = LabelEncoder()
                self.df[col] = le.fit_transform(self.df[col])
                self.label_encoders[col] = le
        
        # Separate features and target
        # Support both 'left' (old format) and 'attrition' (new format)
        if 'attrition' in self.df.columns:
            self.y = self.df['attrition'].values
            # Drop target and employee_id (if present) from features
            cols_to_drop = ['attrition', 'employee_id']
            if 'joining_date' in self.df.columns:
                # Convert joining_date to numeric features (years since joining)
                current_date = pd.Timestamp('2024-12-31')
                self.df['years_since_joining'] = ((current_date - pd.to_datetime(self.df['joining_date'])).dt.days / 365.25)
                cols_to_drop.append('joining_date')
            self.X = self.df.drop([col for col in cols_to_drop if col in self.df.columns], axis=1)
        elif 'left' in self.df.columns:
            # Backward compatibility with old format
            self.y = self.df['left'].values
            cols_to_drop = ['left', 'employee_id']
            self.X = self.df.drop([col for col in cols_to_drop if col in self.df.columns], axis=1)
        else:
            raise ValueError("Target variable 'attrition' or 'left' not found in dataset")
        
        self.feature_names = self.X.columns.tolist()
        
        print(f"Features: {len(self.feature_names)}")
        print(f"Feature names: {self.feature_names}")
        print(f"Target distribution:\n{pd.Series(self.y).value_counts()}")
        
        # Split data
        self.X_train, self.X_test, self.y_train, self.y_test = train_test_split(
            self.X, self.y, test_size=0.2, random_state=42, stratify=self.y
        )
        
        # Scale features
        self.X_train_scaled = self.scaler.fit_transform(self.X_train)
        self.X_test_scaled = self.scaler.transform(self.X_test)
        self.X_scaled = self.scaler.transform(self.X)  # Store full scaled data for employee predictions
        
        print(f"\nTraining set: {self.X_train.shape[0]} samples")
        print(f"Test set: {self.X_test.shape[0]} samples")
        
    def correlation_matrix_selection(self, threshold=0.8):
        """
        Filter method: Remove highly correlated features using correlation matrix.
        
        Parameters:
        -----------
        threshold : float
            Correlation threshold above which features are considered redundant
        """
        print("\n" + "="*60)
        print("FILTER METHOD: CORRELATION MATRIX")
        print("="*60)
        
        corr_matrix = self.X_train.corr().abs()
        upper_triangle = corr_matrix.where(
            np.triu(np.ones(corr_matrix.shape), k=1).astype(bool)
        )
        
        # Find features to drop
        to_drop = [column for column in upper_triangle.columns 
                  if any(upper_triangle[column] > threshold)]
        
        selected_features = [f for f in self.feature_names if f not in to_drop]
        
        self.selected_features['correlation'] = selected_features
        
        print(f"Features removed due to high correlation (> {threshold}): {to_drop}")
        print(f"Selected features ({len(selected_features)}): {selected_features}")
        
        # Visualize correlation matrix
        plt.figure(figsize=(12, 10))
        sns.heatmap(corr_matrix, annot=True, fmt='.2f', cmap='coolwarm', 
                   center=0, square=True, linewidths=1)
        plt.title('Feature Correlation Matrix', fontsize=16, fontweight='bold')
        plt.tight_layout()
        plt.savefig('correlation_matrix.png', dpi=300, bbox_inches='tight')
        plt.close()
        
        return selected_features
    
    def chi_square_selection(self, k='all'):
        """
        Filter method: Chi-Square test for feature selection.
        
        Parameters:
        -----------
        k : int or 'all'
            Number of top features to select
        """
        print("\n" + "="*60)
        print("FILTER METHOD: CHI-SQUARE TEST")
        print("="*60)
        
        # Discretize continuous features for chi-square test
        X_train_discrete = self.X_train.copy()
        for col in X_train_discrete.columns:
            if X_train_discrete[col].dtype in ['float64', 'int64']:
                X_train_discrete[col] = pd.qcut(X_train_discrete[col], q=5, 
                                                labels=False, duplicates='drop')
        
        # Apply chi-square test
        chi2_selector = SelectKBest(score_func=chi2, k=k)
        chi2_selector.fit(X_train_discrete, self.y_train)
        
        # Get feature scores
        chi2_scores = pd.DataFrame({
            'feature': self.feature_names,
            'chi2_score': chi2_selector.scores_,
            'p_value': chi2_selector.pvalues_
        }).sort_values('chi2_score', ascending=False)
        
        selected_features = chi2_scores[chi2_scores['p_value'] < 0.05]['feature'].tolist()
        
        if k != 'all' and len(selected_features) > k:
            selected_features = selected_features[:k]
        
        self.selected_features['chi_square'] = selected_features
        
        print("Chi-Square Test Results:")
        print(chi2_scores.to_string(index=False))
        print(f"\nSelected features ({len(selected_features)}): {selected_features}")
        
        # Visualize chi-square scores
        plt.figure(figsize=(10, 6))
        plt.barh(range(len(chi2_scores)), chi2_scores['chi2_score'].values)
        plt.yticks(range(len(chi2_scores)), chi2_scores['feature'].values)
        plt.xlabel('Chi-Square Score', fontsize=12)
        plt.title('Chi-Square Feature Scores', fontsize=14, fontweight='bold')
        plt.tight_layout()
        plt.savefig('chi_square_scores.png', dpi=300, bbox_inches='tight')
        plt.close()
        
        return selected_features
    
    def anova_f_test_selection(self, k='all'):
        """
        Filter method: ANOVA F-test for feature selection.
        
        Parameters:
        -----------
        k : int or 'all'
            Number of top features to select
        """
        print("\n" + "="*60)
        print("FILTER METHOD: ANOVA F-TEST")
        print("="*60)
        
        anova_selector = SelectKBest(score_func=f_classif, k=k)
        anova_selector.fit(self.X_train_scaled, self.y_train)
        
        # Get feature scores
        anova_scores = pd.DataFrame({
            'feature': self.feature_names,
            'f_score': anova_selector.scores_,
            'p_value': anova_selector.pvalues_
        }).sort_values('f_score', ascending=False)
        
        selected_features = anova_scores[anova_scores['p_value'] < 0.05]['feature'].tolist()
        
        if k != 'all' and len(selected_features) > k:
            selected_features = selected_features[:k]
        
        self.selected_features['anova'] = selected_features
        
        print("ANOVA F-Test Results:")
        print(anova_scores.to_string(index=False))
        print(f"\nSelected features ({len(selected_features)}): {selected_features}")
        
        # Visualize F-scores
        plt.figure(figsize=(10, 6))
        plt.barh(range(len(anova_scores)), anova_scores['f_score'].values)
        plt.yticks(range(len(anova_scores)), anova_scores['feature'].values)
        plt.xlabel('F-Score', fontsize=12)
        plt.title('ANOVA F-Test Feature Scores', fontsize=14, fontweight='bold')
        plt.tight_layout()
        plt.savefig('anova_scores.png', dpi=300, bbox_inches='tight')
        plt.close()
        
        return selected_features
    
    def mutual_information_selection(self, k='all'):
        """
        Filter method: Mutual Information for feature selection.
        
        Parameters:
        -----------
        k : int or 'all'
            Number of top features to select
        """
        print("\n" + "="*60)
        print("FILTER METHOD: MUTUAL INFORMATION")
        print("="*60)
        
        mi_selector = SelectKBest(score_func=mutual_info_classif, k=k)
        mi_selector.fit(self.X_train_scaled, self.y_train)
        
        # Get feature scores
        mi_scores = pd.DataFrame({
            'feature': self.feature_names,
            'mi_score': mi_selector.scores_
        }).sort_values('mi_score', ascending=False)
        
        if k == 'all':
            selected_features = mi_scores['feature'].tolist()
        else:
            selected_features = mi_scores.head(k)['feature'].tolist()
        
        self.selected_features['mutual_information'] = selected_features
        
        print("Mutual Information Results:")
        print(mi_scores.to_string(index=False))
        print(f"\nSelected features ({len(selected_features)}): {selected_features}")
        
        # Visualize MI scores
        plt.figure(figsize=(10, 6))
        plt.barh(range(len(mi_scores)), mi_scores['mi_score'].values)
        plt.yticks(range(len(mi_scores)), mi_scores['feature'].values)
        plt.xlabel('Mutual Information Score', fontsize=12)
        plt.title('Mutual Information Feature Scores', fontsize=14, fontweight='bold')
        plt.tight_layout()
        plt.savefig('mutual_information_scores.png', dpi=300, bbox_inches='tight')
        plt.close()
        
        return selected_features
    
    def recursive_feature_elimination(self, n_features=None):
        """
        Wrapper method: Recursive Feature Elimination (RFE).
        
        Parameters:
        -----------
        n_features : int, optional
            Number of features to select. If None, uses cross-validation.
        """
        print("\n" + "="*60)
        print("WRAPPER METHOD: RECURSIVE FEATURE ELIMINATION (RFE)")
        print("="*60)
        
        if n_features is None:
            n_features = min(10, len(self.feature_names))
        
        estimator = LogisticRegression(random_state=42, max_iter=1000)
        rfe = RFE(estimator=estimator, n_features_to_select=n_features, step=1)
        rfe.fit(self.X_train_scaled, self.y_train)
        
        selected_features = [self.feature_names[i] for i in range(len(self.feature_names)) 
                           if rfe.support_[i]]
        
        self.selected_features['rfe'] = selected_features
        
        # Get feature rankings
        rfe_ranking = pd.DataFrame({
            'feature': self.feature_names,
            'ranking': rfe.ranking_
        }).sort_values('ranking')
        
        print("RFE Feature Rankings:")
        print(rfe_ranking.to_string(index=False))
        print(f"\nSelected features ({len(selected_features)}): {selected_features}")
        
        # Visualize RFE rankings
        plt.figure(figsize=(10, 6))
        plt.barh(range(len(rfe_ranking)), rfe_ranking['ranking'].values)
        plt.yticks(range(len(rfe_ranking)), rfe_ranking['feature'].values)
        plt.xlabel('RFE Ranking (1 = selected)', fontsize=12)
        plt.title('Recursive Feature Elimination Rankings', fontsize=14, fontweight='bold')
        plt.tight_layout()
        plt.savefig('rfe_rankings.png', dpi=300, bbox_inches='tight')
        plt.close()
        
        return selected_features
    
    def lasso_feature_selection(self, alpha=None):
        """
        Embedded method: Lasso Regression for feature selection.
        
        Parameters:
        -----------
        alpha : float, optional
            Regularization strength. If None, uses cross-validation.
        """
        print("\n" + "="*60)
        print("EMBEDDED METHOD: LASSO REGRESSION")
        print("="*60)
        
        if alpha is None:
            # Use cross-validation to find optimal C (inverse of alpha)
            lasso = LogisticRegressionCV(penalty='l1', solver='liblinear', 
                                        cv=5, random_state=42, max_iter=1000, 
                                        scoring='roc_auc', n_jobs=-1)
            lasso.fit(self.X_train_scaled, self.y_train)
            # C is the inverse of alpha, so alpha = 1/C
            C_optimal = lasso.C_[0] if hasattr(lasso.C_, '__len__') else lasso.C_
            alpha = 1.0 / C_optimal
            print(f"Optimal C (from CV): {C_optimal:.6f}, Alpha: {alpha:.6f}")
        else:
            lasso = LogisticRegression(penalty='l1', solver='liblinear', 
                                      C=1/alpha, random_state=42, max_iter=1000)
            lasso.fit(self.X_train_scaled, self.y_train)
        
        # Get feature coefficients (LogisticRegression returns 2D array for binary classification)
        coefficients = lasso.coef_[0] if lasso.coef_.ndim > 1 else lasso.coef_
        
        lasso_scores = pd.DataFrame({
            'feature': self.feature_names,
            'coefficient': coefficients,
            'abs_coefficient': np.abs(coefficients)
        }).sort_values('abs_coefficient', ascending=False)
        
        # Select features with non-zero coefficients
        selected_features = lasso_scores[lasso_scores['abs_coefficient'] > 1e-5]['feature'].tolist()
        
        self.selected_features['lasso'] = selected_features
        
        print("Lasso Regression Results:")
        print(lasso_scores.to_string(index=False))
        print(f"\nSelected features ({len(selected_features)}): {selected_features}")
        
        # Visualize Lasso coefficients
        plt.figure(figsize=(10, 6))
        colors = ['red' if x < 0 else 'blue' for x in lasso_scores['coefficient'].values]
        plt.barh(range(len(lasso_scores)), lasso_scores['coefficient'].values, color=colors)
        plt.yticks(range(len(lasso_scores)), lasso_scores['feature'].values)
        plt.xlabel('Lasso Coefficient', fontsize=12)
        plt.title('Lasso Regression Feature Coefficients', fontsize=14, fontweight='bold')
        plt.axvline(x=0, color='black', linestyle='--', linewidth=0.8)
        plt.tight_layout()
        plt.savefig('lasso_coefficients.png', dpi=300, bbox_inches='tight')
        plt.close()
        
        return selected_features
    
    def tree_based_feature_importance(self, n_features=None):
        """
        Embedded method: Tree-based feature importance.
        
        Parameters:
        -----------
        n_features : int, optional
            Number of top features to select
        """
        print("\n" + "="*60)
        print("EMBEDDED METHOD: TREE-BASED FEATURE IMPORTANCE")
        print("="*60)
        
        rf = RandomForestClassifier(n_estimators=100, random_state=42, n_jobs=-1)
        rf.fit(self.X_train, self.y_train)
        
        # Get feature importances
        importance_scores = pd.DataFrame({
            'feature': self.feature_names,
            'importance': rf.feature_importances_
        }).sort_values('importance', ascending=False)
        
        if n_features is None:
            # Select features with importance > mean importance
            threshold = importance_scores['importance'].mean()
            selected_features = importance_scores[
                importance_scores['importance'] > threshold
            ]['feature'].tolist()
        else:
            selected_features = importance_scores.head(n_features)['feature'].tolist()
        
        self.selected_features['tree_importance'] = selected_features
        
        print("Tree-Based Feature Importance:")
        print(importance_scores.to_string(index=False))
        print(f"\nSelected features ({len(selected_features)}): {selected_features}")
        
        # Visualize feature importances
        plt.figure(figsize=(10, 6))
        plt.barh(range(len(importance_scores)), importance_scores['importance'].values)
        plt.yticks(range(len(importance_scores)), importance_scores['feature'].values)
        plt.xlabel('Feature Importance', fontsize=12)
        plt.title('Random Forest Feature Importance', fontsize=14, fontweight='bold')
        plt.tight_layout()
        plt.savefig('tree_importance.png', dpi=300, bbox_inches='tight')
        plt.close()
        
        return selected_features
    
    def boruta_feature_selection(self, n_estimators=100, max_iter=100):
        """
        Boruta algorithm for feature selection validation.
        
        Parameters:
        -----------
        n_estimators : int
            Number of trees in Random Forest
        max_iter : int
            Maximum number of iterations
        """
        print("\n" + "="*60)
        print("BORUTA ALGORITHM FOR FEATURE VALIDATION")
        print("="*60)
        
        try:
            from boruta import BorutaPy
            
            rf = RandomForestClassifier(n_estimators=n_estimators, 
                                       random_state=42, n_jobs=-1, max_depth=5)
            boruta_selector = BorutaPy(rf, n_estimators='auto', verbose=2, 
                                      random_state=42, max_iter=max_iter)
            boruta_selector.fit(self.X_train.values, self.y_train)
            
            # Get feature rankings
            selected_features = [self.feature_names[i] for i in range(len(self.feature_names)) 
                               if boruta_selector.support_[i]]
            
            tentative_features = [self.feature_names[i] for i in range(len(self.feature_names)) 
                                if boruta_selector.support_weak_[i]]
            
            self.selected_features['boruta'] = selected_features
            
            print(f"\nConfirmed features ({len(selected_features)}): {selected_features}")
            if tentative_features:
                print(f"Tentative features ({len(tentative_features)}): {tentative_features}")
            
            # Visualize Boruta rankings
            boruta_ranking = pd.DataFrame({
                'feature': self.feature_names,
                'ranking': boruta_selector.ranking_,
                'selected': boruta_selector.support_
            }).sort_values('ranking')
            
            plt.figure(figsize=(10, 6))
            colors = ['green' if x else 'red' for x in boruta_ranking['selected'].values]
            plt.barh(range(len(boruta_ranking)), boruta_ranking['ranking'].values, color=colors)
            plt.yticks(range(len(boruta_ranking)), boruta_ranking['feature'].values)
            plt.xlabel('Boruta Ranking (1 = confirmed)', fontsize=12)
            plt.title('Boruta Feature Selection Results', fontsize=14, fontweight='bold')
            plt.tight_layout()
            plt.savefig('boruta_rankings.png', dpi=300, bbox_inches='tight')
            plt.close()
            
            return selected_features
            
        except ImportError:
            print("Boruta package not installed. Install with: pip install Boruta")
            print("Skipping Boruta feature selection...")
            return []
    
    def compare_feature_selection_methods(self):
        """
        Compare and visualize results from all feature selection methods.
        """
        print("\n" + "="*60)
        print("FEATURE SELECTION METHODS COMPARISON")
        print("="*60)
        
        # Create comparison DataFrame
        all_features = set(self.feature_names)
        comparison_data = []
        
        for method, features in self.selected_features.items():
            for feature in all_features:
                comparison_data.append({
                    'feature': feature,
                    'method': method,
                    'selected': 1 if feature in features else 0
                })
        
        comparison_df = pd.DataFrame(comparison_data)
        pivot_df = comparison_df.pivot(index='feature', columns='method', values='selected')
        pivot_df = pivot_df.fillna(0)
        
        # Calculate consensus score
        pivot_df['consensus'] = pivot_df.sum(axis=1)
        pivot_df = pivot_df.sort_values('consensus', ascending=False)
        
        print("\nFeature Selection Consensus:")
        print(pivot_df.to_string())
        
        # Visualize comparison
        plt.figure(figsize=(14, 8))
        sns.heatmap(pivot_df.drop('consensus', axis=1), annot=True, fmt='d', 
                   cmap='RdYlGn', cbar_kws={'label': 'Selected (1) / Not Selected (0)'})
        plt.title('Feature Selection Methods Comparison', fontsize=16, fontweight='bold')
        plt.xlabel('Feature Selection Method', fontsize=12)
        plt.ylabel('Feature', fontsize=12)
        plt.tight_layout()
        plt.savefig('feature_selection_comparison.png', dpi=300, bbox_inches='tight')
        plt.close()
        
        # Get consensus features (selected by majority of methods)
        consensus_features = pivot_df[pivot_df['consensus'] >= len(self.selected_features) / 2].index.tolist()
        self.selected_features['consensus'] = consensus_features
        
        print(f"\nConsensus features (selected by ≥50% methods): {consensus_features}")
        
        return consensus_features
    
    def build_models(self, feature_set='consensus'):
        """
        Build predictive models using selected features.
        
        Parameters:
        -----------
        feature_set : str
            Which feature set to use ('consensus' or specific method name)
        """
        print("\n" + "="*60)
        print("BUILDING PREDICTIVE MODELS")
        print("="*60)
        
        if feature_set not in self.selected_features:
            print(f"Feature set '{feature_set}' not found. Using all features.")
            selected_features = self.feature_names
        else:
            selected_features = self.selected_features[feature_set]
        
        print(f"Using {len(selected_features)} features: {selected_features}")
        
        # Get indices of selected features
        feature_indices = [self.feature_names.index(f) for f in selected_features]
        self.feature_indices = feature_indices  # Store for employee-level predictions
        self.selected_feature_set = feature_set  # Store feature set name
        
        X_train_selected = self.X_train_scaled[:, feature_indices]
        X_test_selected = self.X_test_scaled[:, feature_indices]
        
        # Model 1: Logistic Regression
        print("\n--- Logistic Regression ---")
        lr_model = LogisticRegression(random_state=42, max_iter=1000)
        lr_model.fit(X_train_selected, self.y_train)
        
        lr_pred = lr_model.predict(X_test_selected)
        lr_pred_proba = lr_model.predict_proba(X_test_selected)[:, 1]
        
        lr_metrics = {
            'accuracy': accuracy_score(self.y_test, lr_pred),
            'precision': precision_score(self.y_test, lr_pred),
            'recall': recall_score(self.y_test, lr_pred),
            'f1': f1_score(self.y_test, lr_pred),
            'roc_auc': roc_auc_score(self.y_test, lr_pred_proba)
        }
        
        self.models['logistic_regression'] = lr_model
        self.results['logistic_regression'] = lr_metrics
        
        print(f"Accuracy: {lr_metrics['accuracy']:.4f}")
        print(f"Precision: {lr_metrics['precision']:.4f}")
        print(f"Recall: {lr_metrics['recall']:.4f}")
        print(f"F1-Score: {lr_metrics['f1']:.4f}")
        print(f"ROC-AUC: {lr_metrics['roc_auc']:.4f}")
        
        # Model 2: Random Forest
        print("\n--- Random Forest ---")
        rf_model = RandomForestClassifier(n_estimators=100, random_state=42, n_jobs=-1)
        rf_model.fit(X_train_selected, self.y_train)
        
        rf_pred = rf_model.predict(X_test_selected)
        rf_pred_proba = rf_model.predict_proba(X_test_selected)[:, 1]
        
        rf_metrics = {
            'accuracy': accuracy_score(self.y_test, rf_pred),
            'precision': precision_score(self.y_test, rf_pred),
            'recall': recall_score(self.y_test, rf_pred),
            'f1': f1_score(self.y_test, rf_pred),
            'roc_auc': roc_auc_score(self.y_test, rf_pred_proba)
        }
        
        self.models['random_forest'] = rf_model
        self.results['random_forest'] = rf_metrics
        
        print(f"Accuracy: {rf_metrics['accuracy']:.4f}")
        print(f"Precision: {rf_metrics['precision']:.4f}")
        print(f"Recall: {rf_metrics['recall']:.4f}")
        print(f"F1-Score: {rf_metrics['f1']:.4f}")
        print(f"ROC-AUC: {rf_metrics['roc_auc']:.4f}")
        
        # Visualize model comparison
        self._visualize_model_comparison()
        
        # Print detailed classification reports
        print("\n" + "-"*60)
        print("Logistic Regression - Classification Report:")
        print("-"*60)
        print(classification_report(self.y_test, lr_pred, target_names=['Stayed', 'Left']))
        
        print("\n" + "-"*60)
        print("Random Forest - Classification Report:")
        print("-"*60)
        print(classification_report(self.y_test, rf_pred, target_names=['Stayed', 'Left']))
        
        return self.models, self.results
    
    def _visualize_model_comparison(self):
        """Visualize comparison of model performance."""
        if not self.results:
            return
        
        metrics = ['accuracy', 'precision', 'recall', 'f1', 'roc_auc']
        models = list(self.results.keys())
        
        x = np.arange(len(metrics))
        width = 0.35
        
        fig, ax = plt.subplots(figsize=(12, 6))
        
        for i, model in enumerate(models):
            values = [self.results[model][metric] for metric in metrics]
            ax.bar(x + i*width, values, width, label=model.replace('_', ' ').title())
        
        ax.set_xlabel('Metrics', fontsize=12)
        ax.set_ylabel('Score', fontsize=12)
        ax.set_title('Model Performance Comparison', fontsize=14, fontweight='bold')
        ax.set_xticks(x + width/2)
        ax.set_xticklabels([m.replace('_', ' ').title() for m in metrics])
        ax.legend()
        ax.set_ylim([0, 1])
        ax.grid(axis='y', alpha=0.3)
        
        plt.tight_layout()
        plt.savefig('model_comparison.png', dpi=300, bbox_inches='tight')
        plt.close()
    
    def predict_employee_attrition_risk(self, employee_data=None, use_all_data=False):
        """
        Predict attrition risk for individual employees.
        
        Parameters:
        -----------
        employee_data : pandas.DataFrame, optional
            DataFrame with employee data. If None, uses all employees from self.df
        use_all_data : bool
            If True, uses all data (train + test) for predictions
            
        Returns:
        --------
        pandas.DataFrame with employee predictions including:
        - Original employee data
        - Attrition risk probability
        - Predicted class (0=Stay, 1=Leave)
        - Risk level (Low/Medium/High)
        """
        if self.models is None or len(self.models) == 0:
            raise ValueError("Models not trained. Run build_models() first.")
        
        if self.feature_indices is None:
            raise ValueError("Feature indices not set. Run build_models() first.")
        
        # Use all data if requested, otherwise use test set
        if use_all_data:
            X_data = self.X_scaled if hasattr(self, 'X_scaled') else self.scaler.transform(self.X)
            employee_df = self.df.copy()
        else:
            X_data = self.X_test_scaled
            # Get test set indices (same split as in preprocess_data)
            from sklearn.model_selection import train_test_split
            _, test_indices = train_test_split(
                range(len(self.df)), test_size=0.2, random_state=42, 
                stratify=self.y if self.y is not None else None
            )
            employee_df = self.df.iloc[test_indices].copy().reset_index(drop=True)
        
        # If specific employee data provided
        if employee_data is not None:
            # Preprocess the employee data
            employee_df = employee_data.copy()
            # Need to apply same preprocessing
            # This is simplified - in production, you'd want to save the preprocessor
            X_data = self.scaler.transform(employee_df[self.feature_names].values)
        
        # Get selected features
        X_selected = X_data[:, self.feature_indices]
        
        # Get predictions from both models
        lr_model = self.models.get('logistic_regression')
        rf_model = self.models.get('random_forest')
        
        results = employee_df.copy()
        
        if lr_model:
            lr_proba = lr_model.predict_proba(X_selected)[:, 1]
            lr_pred = lr_model.predict(X_selected)
            results['lr_attrition_risk'] = lr_proba
            results['lr_prediction'] = lr_pred
        
        if rf_model:
            rf_proba = rf_model.predict_proba(X_selected)[:, 1]
            rf_pred = rf_model.predict(X_selected)
            results['rf_attrition_risk'] = rf_proba
            results['rf_prediction'] = rf_pred
        
        # Average risk from both models
        if lr_model and rf_model:
            results['avg_attrition_risk'] = (lr_proba + rf_proba) / 2
            results['prediction'] = ((lr_pred + rf_pred) >= 1).astype(int)
        elif lr_model:
            results['avg_attrition_risk'] = lr_proba
            results['prediction'] = lr_pred
        elif rf_model:
            results['avg_attrition_risk'] = rf_proba
            results['prediction'] = rf_pred
        
        # Add risk level categorization
        results['risk_level'] = pd.cut(
            results['avg_attrition_risk'],
            bins=[0, 0.3, 0.7, 1.0],
            labels=['Low', 'Medium', 'High']
        )
        
        # Add employee ID if not present
        if 'employee_id' not in results.columns:
            # Reset index to get original row numbers, then add 1 for 1-based indexing
            results = results.reset_index(drop=True)
            results.insert(0, 'employee_id', range(1, len(results) + 1))
        
        return results
    
    def get_employee_insights(self, employee_id, employee_predictions_df):
        """
        Get detailed insights for a specific employee.
        
        Parameters:
        -----------
        employee_id : int
            Employee ID
        employee_predictions_df : pandas.DataFrame
            DataFrame from predict_employee_attrition_risk()
            
        Returns:
        --------
        dict with employee insights and recommendations
        """
        employee = employee_predictions_df[employee_predictions_df['employee_id'] == employee_id]
        
        if len(employee) == 0:
            return {"error": "Employee not found"}
        
        emp = employee.iloc[0]
        
        insights = {
            'employee_id': int(emp['employee_id']),
            'attrition_risk': float(emp['avg_attrition_risk']),
            'risk_level': str(emp['risk_level']),
            'prediction': 'High Risk - Likely to Leave' if emp['prediction'] == 1 else 'Low Risk - Likely to Stay',
            'factors': {},
            'recommendations': []
        }
        
        # Analyze key factors
        if 'satisfaction_level' in emp:
            sat = emp['satisfaction_level']
            insights['factors']['satisfaction'] = {
                'value': float(sat),
                'status': 'Low' if sat < 0.5 else 'Medium' if sat < 0.7 else 'High',
                'impact': 'High negative impact' if sat < 0.5 else 'Moderate impact' if sat < 0.7 else 'Positive'
            }
            if sat < 0.5:
                insights['recommendations'].append("Improve employee satisfaction through engagement initiatives")
        
        if 'last_evaluation' in emp:
            eval_score = emp['last_evaluation']
            insights['factors']['evaluation'] = {
                'value': float(eval_score),
                'status': 'Low' if eval_score < 0.5 else 'Medium' if eval_score < 0.7 else 'High'
            }
            if eval_score < 0.5:
                insights['recommendations'].append("Provide performance improvement support and training")
        
        if 'number_project' in emp:
            projects = emp['number_project']
            insights['factors']['workload'] = {
                'value': int(projects),
                'status': 'Overloaded' if projects > 5 else 'Balanced' if projects >= 3 else 'Underutilized'
            }
            if projects > 5:
                insights['recommendations'].append("Reduce workload - employee is handling too many projects")
        
        # Handle both old and new column names
        hours_col = 'average_monthly_hours' if 'average_monthly_hours' in emp else 'average_montly_hours'
        tenure_col = 'time_spent_company' if 'time_spent_company' in emp else 'time_spend_company'
        
        if hours_col in emp:
            hours = emp[hours_col]
            insights['factors']['hours'] = {
                'value': float(hours),
                'status': 'Excessive' if hours > 250 else 'High' if hours > 200 else 'Normal'
            }
            if hours > 250:
                insights['recommendations'].append("Address work-life balance - excessive working hours detected")
        
        if tenure_col in emp:
            tenure = emp[tenure_col]
            insights['factors']['tenure'] = {
                'value': int(tenure),
                'status': 'Long-term' if tenure > 6 else 'Mid-term' if tenure >= 3 else 'New'
            }
            if tenure > 6 and emp['avg_attrition_risk'] > 0.5:
                insights['recommendations'].append("Long-term employee showing risk - consider retention strategies")
        
        # New columns
        if 'age' in emp:
            age = emp['age']
            insights['factors']['age'] = {
                'value': int(age),
                'status': 'Young' if age < 30 else 'Mid-career' if age < 45 else 'Senior'
            }
            if age < 25 and emp['avg_attrition_risk'] > 0.5:
                insights['recommendations'].append("Young employee showing risk - provide mentorship and growth opportunities")
        
        if 'experience_years' in emp:
            exp = emp['experience_years']
            insights['factors']['experience'] = {
                'value': float(exp),
                'status': 'Junior' if exp < 3 else 'Mid-level' if exp < 7 else 'Senior'
            }
        
        if 'performance_rating' in emp:
            rating = emp['performance_rating']
            insights['factors']['performance'] = {
                'value': int(rating),
                'status': 'Needs Improvement' if rating < 3 else 'Good' if rating < 4 else 'Excellent'
            }
            if rating < 3:
                insights['recommendations'].append("Low performance rating - provide support and development plan")
        
        if 'education' in emp:
            education = emp['education']
            insights['factors']['education'] = {
                'value': str(education),
                'status': 'Level: ' + str(education)
            }
        
        if 'promotion_last_5years' in emp:
            promoted = emp['promotion_last_5years']
            insights['factors']['promotion'] = {
                'value': 'Yes' if promoted == 1 else 'No',
                'status': 'Promoted' if promoted == 1 else 'Not Promoted'
            }
            if promoted == 0 and emp['avg_attrition_risk'] > 0.5:
                insights['recommendations'].append("Consider promotion or career development opportunities")
        
        if 'salary' in emp:
            salary = emp['salary']
            insights['factors']['salary'] = {
                'value': str(salary),
                'status': 'Low' if salary == 'low' else 'Medium' if salary == 'medium' else 'High'
            }
            if salary == 'low' and emp['avg_attrition_risk'] > 0.5:
                insights['recommendations'].append("Review compensation - low salary may be a retention risk")
        
        if len(insights['recommendations']) == 0:
            insights['recommendations'].append("Employee shows low attrition risk - maintain current engagement levels")
        
        return insights
    
    def generate_report(self):
        """
        Generate comprehensive analysis report.
        """
        print("\n" + "="*60)
        print("COMPREHENSIVE ANALYSIS REPORT")
        print("="*60)
        
        print("\n1. DATASET OVERVIEW")
        print(f"   Total samples: {len(self.df)}")
        print(f"   Features: {len(self.feature_names)}")
        print(f"   Attrition rate: {self.y.mean():.2%}")
        
        print("\n2. FEATURE SELECTION SUMMARY")
        for method, features in self.selected_features.items():
            print(f"   {method.upper()}: {len(features)} features")
            print(f"      {features}")
        
        print("\n3. MODEL PERFORMANCE")
        for model_name, metrics in self.results.items():
            print(f"\n   {model_name.upper().replace('_', ' ')}:")
            for metric, value in metrics.items():
                print(f"      {metric}: {value:.4f}")
        
        print("\n4. KEY INSIGHTS")
        if 'consensus' in self.selected_features:
            print(f"   Most important features (consensus): {self.selected_features['consensus']}")
        
        print("\n" + "="*60)
        print("Analysis complete! Check generated visualizations.")
        print("="*60)


def main():
    """
    Main function to run the complete HR Analytics pipeline.
    """
    # Initialize HR Analytics
    hr = HRAnalytics()
    
    # Load sample data (or use hr.load_sample_data() if no CSV provided)
    hr.load_sample_data()
    
    # Preprocess data
    hr.preprocess_data()
    
    # Apply filter methods
    hr.correlation_matrix_selection(threshold=0.8)
    hr.chi_square_selection(k='all')
    hr.anova_f_test_selection(k='all')
    hr.mutual_information_selection(k='all')
    
    # Apply wrapper methods
    hr.recursive_feature_elimination(n_features=8)
    
    # Apply embedded methods
    hr.lasso_feature_selection()
    hr.tree_based_feature_importance()
    
    # Apply Boruta algorithm
    hr.boruta_feature_selection()
    
    # Compare all methods
    hr.compare_feature_selection_methods()
    
    # Build predictive models
    hr.build_models(feature_set='consensus')
    
    # Generate final report
    hr.generate_report()


if __name__ == "__main__":
    main()

