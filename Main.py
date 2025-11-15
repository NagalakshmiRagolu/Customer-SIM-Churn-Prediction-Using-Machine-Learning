<<<<<<< HEAD
<<<<<<< HEAD
'''
Customer Retention Prediction System - Main Processing Pipeline
'''

import warnings
warnings.filterwarnings('ignore')

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('TkAgg')
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
import seaborn as sns
import sys
import os
import pickle
import time
from functools import reduce

from sklearn.model_selection import train_test_split, GridSearchCV
from feature_engine.imputation import RandomSampleImputer, MeanMedianImputer, CategoricalImputer
from sklearn.preprocessing import LabelEncoder, OneHotEncoder as SkOneHotEncoder, StandardScaler, label_binarize
from sklearn.feature_selection import VarianceThreshold, mutual_info_classif
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix, roc_auc_score, roc_curve, auc
from sklearn.naive_bayes import GaussianNB
from sklearn.linear_model import LogisticRegression
from sklearn.neighbors import KNeighborsClassifier
from sklearn.ensemble import RandomForestClassifier, AdaBoostClassifier, GradientBoostingClassifier
from sklearn.ensemble import GradientBoostingClassifier
from sklearn.model_selection import RandomizedSearchCV
from sklearn.tree import DecisionTreeClassifier
from sklearn.svm import SVC
from scipy.stats import chi2_contingency, f_oneway
from imblearn.over_sampling import SMOTE
from sklearn.compose import ColumnTransformer
import xgboost as xgb

from log_code import setup_logging
logger = setup_logging('main1')
from VGN import cardinality_analysis


class STOCK_MARKET:
    def __init__(self, path):
        try:
            self.path = path
            self.df = None
            logger.info("STOCK_MARKET instance initialized.")
        except Exception:
            e_t, e_m, e_lin = sys.exc_info()
            logger.info(f"error from line no {e_lin.tb_lineno} because {e_m}:")

    def load_data(self):
        try:
            self.df = pd.read_csv(self.path)
            logger.info(f"Data Loaded Successfully: {self.df.shape}")
            logger.info("Data info logged.")

            # Convert numeric columns to numeric
            numeric_cols = ['TotalCharges', 'MonthlyCharges', 'tenure']
            for col in numeric_cols:
                if col in self.df.columns:
                    self.df[col] = pd.to_numeric(self.df[col], errors='coerce')

            # Map sim column directly
            if 'sim' in self.df.columns:
                self.df['sim'] = self.df['sim'].map({'Jio': 1, 'Airtel': 2, 'Vi': 3, 'BSNL': 4})

            # Column summaries
            self.int_columns = self.df.select_dtypes(include=['int64'])
            self.float_columns = self.df.select_dtypes(include=['float64'])
            self.object_columns = self.df.select_dtypes(include=['object'])

            logger.info(f"Integer columns: {list(self.int_columns.columns)}")
            logger.info(f"Float columns: {list(self.float_columns.columns)}")
            logger.info(f"Object columns: {list(self.object_columns.columns)}")

            # Replace hidden empty strings with NaN
            self.df.replace(r'^\s*$', np.nan, regex=True, inplace=True)

            # Cardinality analysis
            self.cardinality = cardinality_analysis(self.df, logger)

        except Exception as e:
            logger.info(f"Error occurred while loading data: {e}")

    def splitting_data(self):
        try:
            # Drop customerID column directly
            if 'customerID' in self.df.columns:
                self.df = self.df.drop('customerID', axis=1)

            # Split features and target
            self.X = self.df.iloc[:, :-1]
            self.y = self.df.iloc[:, -1]

            # Convert y to numeric labels
            self.y = LabelEncoder().fit_transform(self.y.astype(str))

            # Train-test split
            self.X_train, self.X_test, self.y_train, self.y_test = train_test_split(
                self.X, self.y, test_size=0.2, random_state=42)
            # Separate numeric and categorical columns
            self.X_train_num = self.X_train.select_dtypes(include=[np.number])
            self.X_train_cat = self.X_train.select_dtypes(exclude=[np.number])
            self.X_test_num = self.X_test.select_dtypes(include=[np.number])
            self.X_test_cat = self.X_test.select_dtypes(exclude=[np.number])

            logger.info(f"Split done: X_train {self.X_train.shape}, X_test {self.X_test.shape}")

        except Exception:
            e_t, e_m, e_lin = sys.exc_info()
            logger.info(f"error from line no {e_lin.tb_lineno} because {e_m}:")

    def handle_missing_values(self):
        try:
            # Convert TotalCharges to numeric
            if 'TotalCharges' in self.X_train.columns:
                self.X_train['TotalCharges'] = pd.to_numeric(self.X_train['TotalCharges'], errors='coerce')
                self.X_test['TotalCharges'] = pd.to_numeric(self.X_test['TotalCharges'], errors='coerce')

                # Mean / Median / Random Sample Imputation for TotalCharges
                self.median_imp = MeanMedianImputer(imputation_method='median', variables=['TotalCharges'])
                self.X_train['TotalCharges_FE_median'] = self.median_imp.fit_transform(self.X_train[['TotalCharges']])['TotalCharges']
                self.X_test['TotalCharges_FE_median'] = self.median_imp.transform(self.X_test[['TotalCharges']])['TotalCharges']

                self.mean_imp = MeanMedianImputer(imputation_method='mean', variables=['TotalCharges'])
                self.X_train['TotalCharges_FE_mean'] = self.mean_imp.fit_transform(self.X_train[['TotalCharges']])['TotalCharges']
                self.X_test['TotalCharges_FE_mean'] = self.mean_imp.transform(self.X_test[['TotalCharges']])['TotalCharges']

                self.random_imp = RandomSampleImputer(variables=['TotalCharges'], random_state=42)
                self.X_train['TotalCharges_FE_random'] = self.random_imp.fit_transform(self.X_train[['TotalCharges']])['TotalCharges']
                self.X_test['TotalCharges_FE_random'] = self.random_imp.transform(self.X_test[['TotalCharges']])['TotalCharges']

            # Mode Imputation for InternetService
            if 'InternetService' in self.X_train.columns:
                self.mode_imp = CategoricalImputer(imputation_method='frequent', variables=['InternetService'])
                self.X_train['InternetService_FE_mode'] = self.mode_imp.fit_transform(self.X_train[['InternetService']])['InternetService']
                self.X_test['InternetService_FE_mode'] = self.mode_imp.transform(self.X_test[['InternetService']])['InternetService']

            logger.info("Missing value feature engineering done.")

        except Exception:
            e_t, e_m, e_lin = sys.exc_info()
            logger.info(f"error from line no {e_lin.tb_lineno} because {e_m}:")

    def encode_categorical(self):
        try:
            nominal_cols = ['gender', 'Partner', 'Dependents', 'PhoneService', 'MultipleLines',
                            'InternetService', 'OnlineSecurity', 'OnlineBackup', 'DeviceProtection',
                            'TechSupport', 'StreamingTV', 'StreamingMovies', 'PaperlessBilling', 'PaymentMethod']

            # Filter to only existing columns
            nominal_cols = [col for col in nominal_cols if col in self.X_train.columns]

            # Label encode Contract column
            if 'Contract' in self.X_train.columns:
                le = LabelEncoder()
                self.X_train['Contract'] = le.fit_transform(self.X_train['Contract'].astype(str))
                self.X_test['Contract'] = le.transform(self.X_test['Contract'].astype(str))

            # One-hot encode nominal columns
            if len(nominal_cols) > 0:
                ohe = SkOneHotEncoder(drop='first', sparse_output=False, handle_unknown='ignore')
                ohe.fit(self.X_train[nominal_cols])

                Xtr_ohe = pd.DataFrame(ohe.transform(self.X_train[nominal_cols]),columns=ohe.get_feature_names_out(nominal_cols),
                                         index=self.X_train.index)
                Xte_ohe = pd.DataFrame(ohe.transform(self.X_test[nominal_cols]),columns=ohe.get_feature_names_out(nominal_cols),
                                         index=self.X_test.index)
                self.X_train = pd.concat([self.X_train.drop(columns=nominal_cols).reset_index(drop=True),
                                          Xtr_ohe.reset_index(drop=True)], axis=1)
                self.X_test = pd.concat([self.X_test.drop(columns=nominal_cols).reset_index(drop=True),
                                         Xte_ohe.reset_index(drop=True)], axis=1)

            logger.info("Encoding completed.")

        except Exception:
            e_t, e_m, e_lin = sys.exc_info()
            logger.info(f"error from line no {e_lin.tb_lineno} because {e_m}:")

    def variable_transformations(self):
        try:
            self.num_cols = self.X_train.select_dtypes(include=[np.number]).columns
            self.Xtr = self.X_train.copy()
            self.Xts = self.X_test.copy()

            if len(self.num_cols) > 0:
                # Log transformation
                self.Xtr = pd.concat([self.Xtr, np.log1p(self.Xtr[self.num_cols]).add_prefix('Log_')], axis=1)
                self.Xts = pd.concat([self.Xts, np.log1p(self.Xts[self.num_cols]).add_prefix('Log_')], axis=1)

                # Reciprocal transformation
                self.Xtr = pd.concat([self.Xtr, (1 / (self.Xtr[self.num_cols] + 1e-6)).add_prefix('Reciprocal_')], axis=1)
                self.Xts = pd.concat([self.Xts, (1 / (self.Xts[self.num_cols] + 1e-6)).add_prefix('Reciprocal_')], axis=1)

                # Square root transformation
                self.Xtr = pd.concat([self.Xtr, np.sqrt(self.Xtr[self.num_cols].clip(lower=0)).add_prefix('Sqrt_')], axis=1)
                self.Xts = pd.concat([self.Xts, np.sqrt(self.Xts[self.num_cols].clip(lower=0)).add_prefix('Sqrt_')], axis=1)

                # Update X_train and X_test
                self.X_train = self.Xtr
                self.X_test = self.Xts

            logger.info(f"Variable transformations applied. New X_train shape: {self.Xtr.shape}")

        except Exception:
            e_t, e_m, e_lin = sys.exc_info()
            logger.info(f"error from line no {e_lin.tb_lineno} because {e_m}:")

    def find_outliers(self):
        try:
            self.method = 'iqr'
            self.outlier_report = {}

            # Ensure num_cols is defined
            if not hasattr(self, 'num_cols') or len(self.num_cols) == 0:
                self.num_cols = self.X_train.select_dtypes(include=[np.number]).columns

            # Combine datasets
            self.df_combined = pd.concat([self.X_train, self.X_test], axis=0)
            self.Xtr = self.X_train.copy()

            # Outlier detection using IQR
            if len(self.num_cols) > 0:
                for col in self.num_cols:
                    q1 = self.Xtr[col].quantile(0.25)
                    q3 = self.Xtr[col].quantile(0.75)
                    iqr = q3 - q1
                    lower = q1 - 1.5 * iqr
                    upper = q3 + 1.5 * iqr
                    mask = (self.Xtr[col] < lower) | (self.Xtr[col] > upper)
                    self.outlier_report[col] = int(mask.sum())

            logger.info(f"Outlier report: {self.outlier_report}")

            # Visualization: boxplots (first 3 numeric columns)
            if len(self.num_cols) >= 3:
                first3 = list(self.num_cols[:3])
                plt.figure(figsize=(12, 4))
                self.Xtr[first3].boxplot()
                plt.title('Boxplots (first 3 numeric columns) - Before Outlier Handling', fontsize=12)
                plt.grid(False)
                plt.ylabel('Value')
                plt.tight_layout()
                plt.savefig('outliers_before.png', bbox_inches='tight')
                logger.info("Saved outliers_before.png")
                plt.show(block=True)
                time.sleep(2)
                plt.close('all')

        except Exception:
            e_t, e_m, e_lin = sys.exc_info()
            logger.info(f"error from line no {e_lin.tb_lineno} because {e_m}:")

    def handle_outliers(self):
        try:
            self.Xtr = self.X_train.copy()
            self.Xte = self.X_test.copy()
            self.cap_quantile = 0.05

            # Ensure num_cols is defined
            if not hasattr(self, 'num_cols') or len(self.num_cols) == 0:
                self.num_cols = self.X_train.select_dtypes(include=[np.number]).columns

            if len(self.num_cols) > 0:
                # Quantile capping
                lower_q = (1 - self.cap_quantile) / 2
                upper_q = 1 - lower_q

                caps_lower = self.Xtr[self.num_cols].quantile(lower_q)
                caps_upper = self.Xtr[self.num_cols].quantile(upper_q)

                self.Xtr[self.num_cols] = self.Xtr[self.num_cols].clip(lower=caps_lower, upper=caps_upper, axis=1)
                self.Xte[self.num_cols] = self.Xte[self.num_cols].clip(lower=caps_lower, upper=caps_upper, axis=1)

                self.X_train = self.Xtr.reset_index(drop=True)
                self.X_test = self.Xte.reset_index(drop=True)

                logger.info("Outliers capped by quantiles.")

                # Visualization: boxplots after capping (first 3 numeric columns)
                if len(self.num_cols) >= 3:
                    first3 = list(self.num_cols[:3])
                    plt.figure(figsize=(12, 4))
                    self.Xtr[first3].boxplot()
                    plt.title('Boxplots After Outlier Capping (first 3 numeric columns)', fontsize=12)
                    plt.grid(False)
                    plt.ylabel('Value')
                    plt.tight_layout()
                    plt.savefig('outliers_after.png', bbox_inches='tight')
                    logger.info("Saved outliers_after.png")
                    plt.show(block=True)
                    time.sleep(2)
                    plt.close('all')

        except Exception:
            e_t, e_m, e_lin = sys.exc_info()
            logger.info(f"error from line no {e_lin.tb_lineno} because {e_m}:")

    def filter_methods(self):
        try:
            logger.info("Starting Filter Techniques for Feature Selection.")

            # Combine train and test
            self.df_combined = pd.concat([self.X_train, self.X_test], axis=0)
            num_cols = self.df_combined.select_dtypes(include=[np.number]).columns

            if len(num_cols) > 0:
                # Variance Threshold - remove constant features
                vt_const = VarianceThreshold(threshold=0)
                vt_const.fit(self.df_combined[num_cols])
                non_const = self.df_combined[num_cols].columns[vt_const.get_support()]

                # Variance Threshold - remove quasi-constant features
                if len(non_const) > 0:
                    vt_quasi = VarianceThreshold(threshold=0.01)
                    vt_quasi.fit(self.df_combined[non_const])
                    selected = self.df_combined[non_const].columns[vt_quasi.get_support()]

                    # Additional filter transformations on numeric columns
                    # Reciprocal transformation
                    reciprocal_cols = {}
                    for col in selected:
                        reciprocal_cols[f'Reciprocal_{col}'] = 1 / (self.df_combined[col] + 1e-6)
                    reciprocal_df = pd.DataFrame(reciprocal_cols, index=self.df_combined.index)

                    # Exponential transformation
                    exp_cols = {}
                    for col in selected:
                        exp_cols[f'Exp_{col}'] = np.exp(self.df_combined[col].clip(lower=-10, upper=10))
                    exp_df = pd.DataFrame(exp_cols, index=self.df_combined.index)

                    # Keep selected numeric + transformed columns + all non-numeric
                    df_selected = pd.concat([self.df_combined[selected.tolist()],reciprocal_df,exp_df,self.df_combined.drop(columns=num_cols)],
                                            axis=1)

                    # Split back into train and test
                    n_train = self.X_train.shape[0]
                    self.X_train = df_selected.iloc[:n_train].reset_index(drop=True)
                    self.X_test = df_selected.iloc[n_train:].reset_index(drop=True)
                else:
                    # If no non-const columns, keep original structure
                    n_train = self.X_train.shape[0]
                    self.X_train = self.df_combined.iloc[:n_train].reset_index(drop=True)
                    self.X_test = self.df_combined.iloc[n_train:].reset_index(drop=True)
            else:
                # If no numeric columns, keep original structure
                n_train = self.X_train.shape[0]
                self.X_train = self.df_combined.iloc[:n_train].reset_index(drop=True)
                self.X_test = self.df_combined.iloc[n_train:].reset_index(drop=True)

            logger.info("Filter Techniques Completed Successfully")

        except Exception:
            e_t, e_m, e_lin = sys.exc_info()
            logger.info(f"error from line no {e_lin.tb_lineno} because {e_m}:")

    def hypothesis_testing(self):
        try:
            # Combine train and test
            self.df_combined = pd.concat([self.X_train, self.X_test], axis=0)
            num_cols = self.df_combined.select_dtypes(include=[np.number]).columns
            cat_cols = self.df_combined.select_dtypes(include=['object', 'category']).columns

            # T-test on first numeric column vs 0
            if len(num_cols) > 0:
                sample = self.df_combined[num_cols[0]].dropna()
                if len(sample) > 0:
                    t_value = (sample.mean() - 0) / (sample.std(ddof=1) / np.sqrt(len(sample)))
                    logger.info(f"T-Test value: {t_value}")

            # F-test on first two numeric columns
            if len(num_cols) >= 2:
                g1 = self.df_combined[num_cols[0]].dropna()
                g2 = self.df_combined[num_cols[1]].dropna()
                if len(g1) > 0 and len(g2) > 0:
                    var1 = g1.var(ddof=1)
                    var2 = g2.var(ddof=1)
                    f_value = var1 / var2 if var2 != 0 else np.nan
                    logger.info(f"F-Test value: {f_value}")

            # Chi-square test for first two categorical columns
            if len(cat_cols) >= 2:
                cont = pd.crosstab(self.df_combined[cat_cols[0]], self.df_combined[cat_cols[1]])
                if not cont.empty:
                    chi2, p, dof, expected = chi2_contingency(cont)
                    logger.info(f"Chi-Square value: {chi2}")

            # ANOVA for first three numeric columns
            if len(num_cols) >= 3:
                a = self.df_combined[num_cols[0]].dropna()
                b = self.df_combined[num_cols[1]].dropna()
                c = self.df_combined[num_cols[2]].dropna()
                if len(a) > 0 and len(b) > 0 and len(c) > 0:
                    f_stat, pval = f_oneway(a, b, c)
                    logger.info(f"ANOVA F-statistic: {f_stat}")

            # Mutual Information
            if hasattr(self, 'y_train') and self.y_train is not None:
                target_encoded = LabelEncoder().fit_transform(self.y_train) if self.y_train is not None else np.zeros(len(self.X_train))
                X_mi = self.X_train.select_dtypes(include=[np.number]).fillna(0)
                if X_mi.shape[1] > 0:
                    mi_scores = mutual_info_classif(X_mi, target_encoded, random_state=42)
                    mi_df = pd.DataFrame({'Feature': X_mi.columns, 'Mutual_Information': mi_scores})
                    logger.info(f"Mutual Information Scores:\n{mi_df}")

            logger.info("All Statistical Tests completed.")

        # Visualizations

            # T-test distribution
            if len(num_cols) > 0:
                sample = self.df_combined[num_cols[0]].dropna()
                if len(sample) > 0:
                    plt.figure(figsize=(6, 4))
                    plt.hist(sample, bins=30, density=True, alpha=0.7)
                    plt.title(f"T-Test Distribution ({num_cols[0]})")
                    plt.xlabel(num_cols[0])
                    plt.ylabel('Density')
                    plt.grid(False)
                    plt.tight_layout()
                    plt.savefig('t_test_distribution.png', bbox_inches='tight')
                    logger.info("Saved t_test_distribution.png")
                    plt.show(block=True)
                    time.sleep(2)
                    plt.close('all')

            # F-test comparison
            if len(num_cols) >= 2:
                g1 = self.df_combined[num_cols[0]].dropna()
                g2 = self.df_combined[num_cols[1]].dropna()
                if len(g1) > 0 and len(g2) > 0:
                    plt.figure(figsize=(6, 4))
                    plt.hist(g1, bins=30, alpha=0.6, label=str(num_cols[0]), density=True)
                    plt.hist(g2, bins=30, alpha=0.6, label=str(num_cols[1]), density=True)
                    plt.legend()
                    plt.title("F-Test Variance Comparison")
                    plt.xlabel("Value")
                    plt.ylabel("Density")
                    plt.grid(False)
                    plt.tight_layout()
                    plt.savefig('f_test_comparison.png', bbox_inches='tight')
                    logger.info("Saved f_test_comparison.png")
                    plt.show(block=True)
                    time.sleep(2)
                    plt.close('all')

            # Chi-square contingency heatmap
            if len(cat_cols) >= 2:
                cont = pd.crosstab(self.df_combined[cat_cols[0]], self.df_combined[cat_cols[1]])
                if not cont.empty:
                    plt.figure(figsize=(6, 5))
                    arr = cont.values.astype(float)
                    plt.imshow(arr, interpolation='nearest', aspect='auto')
                    plt.colorbar()
                    plt.xticks(range(arr.shape[1]), cont.columns, rotation=45)
                    plt.yticks(range(arr.shape[0]), cont.index)
                    plt.title('Chi-Square Contingency Table (counts)')
                    for (i, j), val in np.ndenumerate(arr):
                        plt.text(j, i, int(val), ha='center', va='center', color='white' if arr.max() > 0 else 'black', fontsize=8)
                    plt.tight_layout()
                    plt.savefig('chi2_contingency.png', bbox_inches='tight')
                    logger.info("Saved chi2_contingency.png")
                    plt.show(block=True)
                    time.sleep(2)
                    plt.close('all')

            # ANOVA group comparison
            if len(num_cols) >= 3:
                a = self.df_combined[num_cols[0]].dropna()
                b = self.df_combined[num_cols[1]].dropna()
                c = self.df_combined[num_cols[2]].dropna()
                if len(a) > 0 and len(b) > 0 and len(c) > 0:
                    plt.figure(figsize=(6, 4))
                    plt.hist(a, bins=30, alpha=0.5, density=True, label=str(num_cols[0]))
                    plt.hist(b, bins=30, alpha=0.5, density=True, label=str(num_cols[1]))
                    plt.hist(c, bins=30, alpha=0.5, density=True, label=str(num_cols[2]))
                    plt.legend()
                    plt.title('ANOVA Group Comparison')
                    plt.xlabel('Value')
                    plt.ylabel('Density')
                    plt.grid(False)
                    plt.tight_layout()
                    plt.savefig('anova_groups.png', bbox_inches='tight')
                    logger.info("Saved anova_groups.png")
                    plt.show(block=True)
                    time.sleep(2)
                    plt.close('all')

            # Mutual information bar chart
            if hasattr(self, 'y_train') and self.y_train is not None:
                target_encoded = LabelEncoder().fit_transform(self.y_train) if self.y_train is not None else np.zeros(len(self.X_train))
                X_mi = self.X_train.select_dtypes(include=[np.number]).fillna(0)
                if X_mi.shape[1] > 0:
                    mi_scores = mutual_info_classif(X_mi, target_encoded, random_state=42)
                    mi_df = pd.DataFrame({'Feature': X_mi.columns, 'Mutual_Information': mi_scores})
                    plt.figure(figsize=(6, max(4, 0.25 * X_mi.shape[1])))
                    ordered = mi_df.sort_values(by='Mutual_Information', ascending=True)
                    plt.barh(ordered['Feature'], ordered['Mutual_Information'])
                    plt.title('Mutual Information Scores')
                    plt.xlabel('Mutual Information')
                    plt.tight_layout()
                    plt.savefig('mutual_info.png', bbox_inches='tight')
                    logger.info("Saved mutual_info.png")
                    plt.show(block=True)
                    time.sleep(2)
                    plt.close('all')

        except Exception:
            e_t, e_m, e_lin = sys.exc_info()
            logger.info(f"error from line no {e_lin.tb_lineno} because {e_m}:")

    def merge_data(self):
        try:
            # Merge numeric and categorical columns
            self.X_train_num = self.X_train.select_dtypes(include=[np.number])
            self.X_train_cat = self.X_train.select_dtypes(exclude=[np.number])
            self.X_test_num = self.X_test.select_dtypes(include=[np.number])
            self.X_test_cat = self.X_test.select_dtypes(exclude=[np.number])

            self.training_data = pd.concat([self.X_train_num, self.X_train_cat], axis=1)
            self.testing_data = pd.concat([self.X_test_num, self.X_test_cat], axis=1)

            logger.info(f"Training_data shape : {self.training_data.shape}")
            logger.info(f"Testing_data shape : {self.testing_data.shape}")
        except Exception:
            er_ty, er_msg, er_lin = sys.exc_info()
            logger.info(f'Issue is : {er_lin.tb_lineno} : due to : {er_msg}')

    def data_balancing(self):
        try:
            logger.info("Before Balancing")

            # Ensure numeric features
            self.training_data = self.training_data.apply(pd.to_numeric, errors='coerce').fillna(0)

            # Ensure labels numeric
            self.y_train = LabelEncoder().fit_transform(self.y_train.astype(str))

            # Apply SMOTE
            sm = SMOTE(random_state=42)
            self.training_data_res, self.y_train_res = sm.fit_resample(self.training_data, self.y_train)

            logger.info("After Balancing")

        except Exception:
            e_t, e_m, e_lin = sys.exc_info()
            logger.info(f"error from line no {e_lin.tb_lineno} because {e_m}:")

    def feature_scalling(self):
        try:
            logger.info("Before Scaling")

            # Ensure numeric
            self.training_data_res = self.training_data_res.apply(pd.to_numeric, errors='coerce').fillna(0)
            self.testing_data = self.testing_data.apply(pd.to_numeric, errors='coerce').fillna(0)

            # Standard scaling
            sc = StandardScaler()
            sc.fit(self.training_data_res)
            self.training_data_res_t = sc.transform(self.training_data_res)
            self.testing_data_t = sc.transform(self.testing_data)

            # Save scaler
            with open('standard_scaler.pkl', 'wb') as t:
                pickle.dump(sc, t)

            # Store scaled data
            self.X_train_scaled = self.training_data_res_t
            self.y_train_bal = self.y_train_res
            self.X_test_scaled = self.testing_data_t
            self.y_test_enc = self.y_test

            logger.info("Feature scaling completed.")

        except Exception:
            e_t, e_m, e_lin = sys.exc_info()
            logger.info(f"error from line no {e_lin.tb_lineno} because {e_m}:")

    def train_models(self):
        try:
     # Prepare arrays
            self.Xtr = pd.DataFrame(self.training_data_res_t).apply(pd.to_numeric, errors='coerce').fillna(0)
            self.ytr = np.asarray(self.y_train_res)
            self.Xte = pd.DataFrame(self.testing_data_t).apply(pd.to_numeric, errors='coerce').fillna(0)
            self.yte = np.asarray(self.y_test)

            logger.info("Starting model training process...")

            # Define models
            self.models = {
                'KNN': KNeighborsClassifier(n_neighbors=5),
                'NaiveBayes': GaussianNB(),
                'LogisticRegression': LogisticRegression(max_iter=1000, random_state=42),
                'DecisionTree': DecisionTreeClassifier(random_state=42),
                'RandomForest': RandomForestClassifier(n_estimators=200, random_state=42),
                'AdaBoost': AdaBoostClassifier(n_estimators=200, random_state=42),
                'GradientBoosting': GradientBoostingClassifier(n_estimators=200, random_state=42),
                'SVM': SVC(probability=True, kernel='rbf', gamma='scale', random_state=42)}

        # XGBoost inclusion
            try:
                self.models['XGBoost'] = xgb.XGBClassifier(use_label_encoder=False, eval_metric='logloss', n_estimators=200, random_state=42)
            except:
                logger.info("XGBoost not available, skipping...")

            self.results = {}

            # Train all models
            for name, model in self.models.items():
                logger.info(f"Training {name} ...")
                model.fit(self.Xtr, self.ytr)
                preds = model.predict(self.Xte)

                # Predict probabilities (works for all models with predict_proba)
                probs = model.predict_proba(self.Xte)[:, 1] if "predict_proba" in dir(model) and model.predict_proba(self.Xte).shape[1] >= 2 else None

                # Metrics
                acc = accuracy_score(self.yte, preds)
                auc_val = roc_auc_score(self.yte, probs) if probs is not None else None
                cr = classification_report(self.yte, preds, output_dict=True)

                # Store results
                self.results[name] = {'accuracy': float(acc),'auc': float(auc_val) if auc_val is not None else None, 'report': cr,'model': model}

                logger.info(f"{name} -> Accuracy: {acc:.4f} | AUC: {auc_val if auc_val is not None else 'n/a'}")

            self.model_results = self.results
            logger.info("All models trained successfully.")
            return self.results

        except Exception:
            e_t, e_m, e_lin = sys.exc_info()
            logger.info(f"error from line no {e_lin.tb_lineno} because {e_m}:")

    def best_model(self):
        try:
            logger.info("Selecting the best model...")

            # Convert model_results dict to DataFrame
            df_res = pd.DataFrame([{'Model': name, 'AUC': res.get('auc') or 0, 'Accuracy': res.get('accuracy') or 0}
                                    for name, res in self.model_results.items()])
            df_res[['AUC', 'Accuracy']] = df_res[['AUC', 'Accuracy']].apply(pd.to_numeric, errors='coerce').fillna(0)

            # Select best model by AUC, then Accuracy
            best_name = df_res.sort_values(['AUC', 'Accuracy'], ascending=False).iloc[0]['Model']
            best_model_obj = self.model_results[best_name]['model']
            self.best_model_obj = best_model_obj

            logger.info(f"Best model: {best_name}")

            # Predict
            preds = best_model_obj.predict(self.Xte)
            probs = best_model_obj.predict_proba(self.Xte)[:, 1] if ("predict_proba" in dir(best_model_obj) and
                    best_model_obj.predict_proba(self.Xte).shape[1] >= 2) else None

            # Metrics
            acc_test = accuracy_score(self.yte, preds)
            auc_test = roc_auc_score(self.yte, probs) if probs is not None else None
            cm = confusion_matrix(self.yte, preds)
            cr = classification_report(self.yte, preds)

            logger.info(f"Test Accuracy: {acc_test:.4f}")
            logger.info(f"Test AUC: {auc_test if auc_test is not None else 'N/A'}")
            logger.info(f"Confusion Matrix:\n{cm}")
            logger.info(f"Classification Report:\n{cr}")

            # ROC Curve
            if probs is not None:
                plt.figure(figsize=(6, 5))
                if probs.ndim == 1:
                    fpr, tpr, _ = roc_curve(self.yte, probs)
                    plt.plot(fpr, tpr, lw=2, label=f'ROC curve (AUC = {auc(fpr, tpr):.3f})')
                    plt.plot([0, 1], [0, 1], linestyle='--')
                    plt.xlabel('False Positive Rate')
                    plt.ylabel('True Positive Rate')
                    plt.title(f'ROC Curve - {best_name}')
                    plt.legend(loc="lower right")
                    plt.grid(False)
                    plt.tight_layout()
                    plt.savefig('roc_best_model.png', bbox_inches='tight')
                    logger.info("Saved roc_best_model.png")
                    plt.show(block=True)
                    time.sleep(2)
                    plt.close('all')
                else:
                    from sklearn.preprocessing import label_binarize
                    y_bin = label_binarize(self.yte, classes=np.unique(self.yte))
                    for i in range(probs.shape[1]):
                        fpr, tpr, _ = roc_curve(y_bin[:, i], probs[:, i])
                        plt.plot(fpr, tpr, lw=1, label=f'Class {i} (AUC={auc(fpr, tpr):.2f})')
                    plt.plot([0, 1], [0, 1], linestyle='--')
                    plt.xlabel('False Positive Rate')
                    plt.ylabel('True Positive Rate')
                    plt.title(f'Multi-class ROC - {best_name}')
                    plt.legend(loc="lower right", fontsize='small')
                    plt.grid(False)
                    plt.tight_layout()
                    plt.savefig('roc_best_model_multi.png', bbox_inches='tight')
                    logger.info("Saved roc_best_model_multi.png")
                    plt.show(block=True)
                    time.sleep(2)
                    plt.close('all')

            # Save best model
            with open(f"{best_name}_best.pkl", "wb") as f:
                pickle.dump(best_model_obj, f)

            logger.info("Best model saved.")

        except Exception:
            e_t, e_m, e_lin = sys.exc_info()
            logger.info(f"error from line no {e_lin.tb_lineno} because {e_m}:")

    def hyperparameter_tuning(self):
        try:
            logger.info("Starting hyperparameter tuning for RandomForest...")

            # Use scaled and balanced data directly
            X_train = self.X_train_scaled
            y_train = self.y_train_bal
            X_test = self.X_test_scaled
            y_test = self.y_test_enc

            # Hyperparameter grid
            param_grid = {'n_estimators': [100, 200],'max_depth': [6, 10, None],'min_samples_split': [2, 5]}

            # Grid search
            rf = RandomForestClassifier(random_state=42)
            grid = GridSearchCV(rf, param_grid=param_grid, cv=3, scoring='roc_auc_ovr', n_jobs=-1)
            grid.fit(X_train, y_train)

            # Get best parameters
            best_params = grid.best_params_
            logger.info(f"Tuned RandomForest Best Parameters: {best_params}")
            best_rf = RandomForestClassifier(**best_params, random_state=42)
            best_rf.fit(X_train, y_train)

            # Predictions
            preds = best_rf.predict(X_test)
            probs = best_rf.predict_proba(X_test) if "predict_proba" in dir(best_rf) else None

            # Metrics
            acc_test = accuracy_score(y_test, preds)
            if probs is not None:
                if probs.shape[1] == 2:
                    auc_test = roc_auc_score(y_test, probs[:, 1])
                else:
                    auc_test = roc_auc_score(y_test, probs, multi_class='ovr', average='macro')
            else:
                auc_test = None

            logger.info(f"Tuned RF Test Accuracy: {acc_test:.4f} | Test AUC: {auc_test if auc_test is not None else 'N/A'}")

            # Confusion and report
            cm = confusion_matrix(y_test, preds)
            cr = classification_report(y_test, preds)
            logger.info(f"Confusion Matrix:\n{cm}")
            logger.info(f"Classification Report:\n{cr}")

            # ROC Curve
            if probs is not None:
                plt.figure(figsize=(6, 5))
                if probs.ndim == 1 or probs.shape[1] == 2:
                    prob_plot = probs[:, 1] if probs.ndim > 1 else probs
                    fpr, tpr, _ = roc_curve(y_test, prob_plot)
                    plt.plot(fpr, tpr, lw=2, label=f'ROC curve (AUC = {auc(fpr, tpr):.3f})')
                else:
                    from sklearn.preprocessing import label_binarize
                    y_bin = label_binarize(y_test, classes=np.unique(y_test))
                    for i in range(probs.shape[1]):
                        fpr, tpr, _ = roc_curve(y_bin[:, i], probs[:, i])
                        plt.plot(fpr, tpr, lw=1, label=f'Class {i} (AUC={auc(fpr, tpr):.2f})')
                plt.plot([0, 1], [0, 1], linestyle='--', color='gray', lw=1)
                plt.xlabel('False Positive Rate')
                plt.ylabel('True Positive Rate')
                plt.title('ROC Curve - Tuned Random Forest')
                plt.legend(loc="lower right", fontsize='small')
                plt.grid(False)
                plt.tight_layout()
                plt.savefig('roc_tuned_rf.png', bbox_inches='tight')
                logger.info("ROC curve plotted and saved as roc_tuned_rf.png")
                plt.show(block=True)
                time.sleep(2)
                plt.close('all')

            # Save tuned model
            with open('best_random_forest.pkl', 'wb') as f:
                pickle.dump(best_rf, f)
            logger.info("Hyperparameter tuning completed and best RandomForest model saved.")

        except Exception:
            e_t, e_m, e_lin = sys.exc_info()
            logger.info(f"Issue is : {e_lin.tb_lineno} : due to : {e_m}")



if __name__ == '__main__':
    try:

        # Update path to match your file location
        path = r'Telco_Data_With_Tax_Gateway_main.csv'
        obj = STOCK_MARKET(path)
        obj.load_data()
        obj.splitting_data()
        obj.handle_missing_values()
        obj.encode_categorical()
        obj.variable_transformations()
        obj.find_outliers()
        obj.handle_outliers()
        obj.filter_methods()
        obj.hypothesis_testing()
        obj.merge_data()
        obj.data_balancing()
        obj.feature_scalling()
        obj.train_models()
        obj.best_model()
        obj.hyperparameter_tuning()
    except Exception:
        e_t, e_m, e_lin = sys.exc_info()
        logger.info(f"error from line no {e_lin.tb_lineno} because {e_m}:")
=======
=======
>>>>>>> 60fde6a5 (Initial upload for Customer SIM Churn Prediction project)
'''
Customer Retention Prediction System - Main Processing Pipeline
'''

import warnings
warnings.filterwarnings('ignore')

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('TkAgg')
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
import seaborn as sns
import sys
import os
import pickle
import time
from functools import reduce

from sklearn.model_selection import train_test_split, GridSearchCV
from feature_engine.imputation import RandomSampleImputer, MeanMedianImputer, CategoricalImputer
from sklearn.preprocessing import LabelEncoder, OneHotEncoder as SkOneHotEncoder, StandardScaler, label_binarize
from sklearn.feature_selection import VarianceThreshold, mutual_info_classif
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix, roc_auc_score, roc_curve, auc
from sklearn.naive_bayes import GaussianNB
from sklearn.linear_model import LogisticRegression
from sklearn.neighbors import KNeighborsClassifier
from sklearn.ensemble import RandomForestClassifier, AdaBoostClassifier, GradientBoostingClassifier
from sklearn.ensemble import GradientBoostingClassifier
from sklearn.model_selection import RandomizedSearchCV
from sklearn.tree import DecisionTreeClassifier
from sklearn.svm import SVC
from scipy.stats import chi2_contingency, f_oneway
from imblearn.over_sampling import SMOTE
from sklearn.compose import ColumnTransformer
import xgboost as xgb

from log_code import setup_logging
logger = setup_logging('main1')
from VGN import cardinality_analysis


class STOCK_MARKET:
    def __init__(self, path):
        try:
            self.path = path
            self.df = None
            logger.info("STOCK_MARKET instance initialized.")
        except Exception:
            e_t, e_m, e_lin = sys.exc_info()
            logger.info(f"error from line no {e_lin.tb_lineno} because {e_m}:")

    def load_data(self):
        try:
            self.df = pd.read_csv(self.path)
            logger.info(f"Data Loaded Successfully: {self.df.shape}")
            logger.info("Data info logged.")

            # Convert numeric columns to numeric
            numeric_cols = ['TotalCharges', 'MonthlyCharges', 'tenure']
            for col in numeric_cols:
                if col in self.df.columns:
                    self.df[col] = pd.to_numeric(self.df[col], errors='coerce')

            # Map sim column directly
            if 'sim' in self.df.columns:
                self.df['sim'] = self.df['sim'].map({'Jio': 1, 'Airtel': 2, 'Vi': 3, 'BSNL': 4})

            # Column summaries
            self.int_columns = self.df.select_dtypes(include=['int64'])
            self.float_columns = self.df.select_dtypes(include=['float64'])
            self.object_columns = self.df.select_dtypes(include=['object'])

            logger.info(f"Integer columns: {list(self.int_columns.columns)}")
            logger.info(f"Float columns: {list(self.float_columns.columns)}")
            logger.info(f"Object columns: {list(self.object_columns.columns)}")

            # Replace hidden empty strings with NaN
            self.df.replace(r'^\s*$', np.nan, regex=True, inplace=True)

            # Cardinality analysis
            self.cardinality = cardinality_analysis(self.df, logger)

        except Exception as e:
            logger.info(f"Error occurred while loading data: {e}")

    def splitting_data(self):
        try:
            # Drop customerID column directly
            if 'customerID' in self.df.columns:
                self.df = self.df.drop('customerID', axis=1)

            # Split features and target
            self.X = self.df.iloc[:, :-1]
            self.y = self.df.iloc[:, -1]

            # Convert y to numeric labels
            self.y = LabelEncoder().fit_transform(self.y.astype(str))

            # Train-test split
            self.X_train, self.X_test, self.y_train, self.y_test = train_test_split(
                self.X, self.y, test_size=0.2, random_state=42)
            # Separate numeric and categorical columns
            self.X_train_num = self.X_train.select_dtypes(include=[np.number])
            self.X_train_cat = self.X_train.select_dtypes(exclude=[np.number])
            self.X_test_num = self.X_test.select_dtypes(include=[np.number])
            self.X_test_cat = self.X_test.select_dtypes(exclude=[np.number])

            logger.info(f"Split done: X_train {self.X_train.shape}, X_test {self.X_test.shape}")

        except Exception:
            e_t, e_m, e_lin = sys.exc_info()
            logger.info(f"error from line no {e_lin.tb_lineno} because {e_m}:")

    def handle_missing_values(self):
        try:
            # Convert TotalCharges to numeric
            if 'TotalCharges' in self.X_train.columns:
                self.X_train['TotalCharges'] = pd.to_numeric(self.X_train['TotalCharges'], errors='coerce')
                self.X_test['TotalCharges'] = pd.to_numeric(self.X_test['TotalCharges'], errors='coerce')

                # Mean / Median / Random Sample Imputation for TotalCharges
                self.median_imp = MeanMedianImputer(imputation_method='median', variables=['TotalCharges'])
                self.X_train['TotalCharges_FE_median'] = self.median_imp.fit_transform(self.X_train[['TotalCharges']])['TotalCharges']
                self.X_test['TotalCharges_FE_median'] = self.median_imp.transform(self.X_test[['TotalCharges']])['TotalCharges']

                self.mean_imp = MeanMedianImputer(imputation_method='mean', variables=['TotalCharges'])
                self.X_train['TotalCharges_FE_mean'] = self.mean_imp.fit_transform(self.X_train[['TotalCharges']])['TotalCharges']
                self.X_test['TotalCharges_FE_mean'] = self.mean_imp.transform(self.X_test[['TotalCharges']])['TotalCharges']

                self.random_imp = RandomSampleImputer(variables=['TotalCharges'], random_state=42)
                self.X_train['TotalCharges_FE_random'] = self.random_imp.fit_transform(self.X_train[['TotalCharges']])['TotalCharges']
                self.X_test['TotalCharges_FE_random'] = self.random_imp.transform(self.X_test[['TotalCharges']])['TotalCharges']

            # Mode Imputation for InternetService
            if 'InternetService' in self.X_train.columns:
                self.mode_imp = CategoricalImputer(imputation_method='frequent', variables=['InternetService'])
                self.X_train['InternetService_FE_mode'] = self.mode_imp.fit_transform(self.X_train[['InternetService']])['InternetService']
                self.X_test['InternetService_FE_mode'] = self.mode_imp.transform(self.X_test[['InternetService']])['InternetService']

            logger.info("Missing value feature engineering done.")

        except Exception:
            e_t, e_m, e_lin = sys.exc_info()
            logger.info(f"error from line no {e_lin.tb_lineno} because {e_m}:")

    def encode_categorical(self):
        try:
            nominal_cols = ['gender', 'Partner', 'Dependents', 'PhoneService', 'MultipleLines',
                            'InternetService', 'OnlineSecurity', 'OnlineBackup', 'DeviceProtection',
                            'TechSupport', 'StreamingTV', 'StreamingMovies', 'PaperlessBilling', 'PaymentMethod']

            # Filter to only existing columns
            nominal_cols = [col for col in nominal_cols if col in self.X_train.columns]

            # Label encode Contract column
            if 'Contract' in self.X_train.columns:
                le = LabelEncoder()
                self.X_train['Contract'] = le.fit_transform(self.X_train['Contract'].astype(str))
                self.X_test['Contract'] = le.transform(self.X_test['Contract'].astype(str))

            # One-hot encode nominal columns
            if len(nominal_cols) > 0:
                ohe = SkOneHotEncoder(drop='first', sparse_output=False, handle_unknown='ignore')
                ohe.fit(self.X_train[nominal_cols])

                Xtr_ohe = pd.DataFrame(ohe.transform(self.X_train[nominal_cols]),columns=ohe.get_feature_names_out(nominal_cols),
                                         index=self.X_train.index)
                Xte_ohe = pd.DataFrame(ohe.transform(self.X_test[nominal_cols]),columns=ohe.get_feature_names_out(nominal_cols),
                                         index=self.X_test.index)
                self.X_train = pd.concat([self.X_train.drop(columns=nominal_cols).reset_index(drop=True),
                                          Xtr_ohe.reset_index(drop=True)], axis=1)
                self.X_test = pd.concat([self.X_test.drop(columns=nominal_cols).reset_index(drop=True),
                                         Xte_ohe.reset_index(drop=True)], axis=1)

            logger.info("Encoding completed.")

        except Exception:
            e_t, e_m, e_lin = sys.exc_info()
            logger.info(f"error from line no {e_lin.tb_lineno} because {e_m}:")

    def variable_transformations(self):
        try:
            self.num_cols = self.X_train.select_dtypes(include=[np.number]).columns
            self.Xtr = self.X_train.copy()
            self.Xts = self.X_test.copy()

            if len(self.num_cols) > 0:
                # Log transformation
                self.Xtr = pd.concat([self.Xtr, np.log1p(self.Xtr[self.num_cols]).add_prefix('Log_')], axis=1)
                self.Xts = pd.concat([self.Xts, np.log1p(self.Xts[self.num_cols]).add_prefix('Log_')], axis=1)

                # Reciprocal transformation
                self.Xtr = pd.concat([self.Xtr, (1 / (self.Xtr[self.num_cols] + 1e-6)).add_prefix('Reciprocal_')], axis=1)
                self.Xts = pd.concat([self.Xts, (1 / (self.Xts[self.num_cols] + 1e-6)).add_prefix('Reciprocal_')], axis=1)

                # Square root transformation
                self.Xtr = pd.concat([self.Xtr, np.sqrt(self.Xtr[self.num_cols].clip(lower=0)).add_prefix('Sqrt_')], axis=1)
                self.Xts = pd.concat([self.Xts, np.sqrt(self.Xts[self.num_cols].clip(lower=0)).add_prefix('Sqrt_')], axis=1)

                # Update X_train and X_test
                self.X_train = self.Xtr
                self.X_test = self.Xts

            logger.info(f"Variable transformations applied. New X_train shape: {self.Xtr.shape}")

        except Exception:
            e_t, e_m, e_lin = sys.exc_info()
            logger.info(f"error from line no {e_lin.tb_lineno} because {e_m}:")

    def find_outliers(self):
        try:
            self.method = 'iqr'
            self.outlier_report = {}

            # Ensure num_cols is defined
            if not hasattr(self, 'num_cols') or len(self.num_cols) == 0:
                self.num_cols = self.X_train.select_dtypes(include=[np.number]).columns

            # Combine datasets
            self.df_combined = pd.concat([self.X_train, self.X_test], axis=0)
            self.Xtr = self.X_train.copy()

            # Outlier detection using IQR
            if len(self.num_cols) > 0:
                for col in self.num_cols:
                    q1 = self.Xtr[col].quantile(0.25)
                    q3 = self.Xtr[col].quantile(0.75)
                    iqr = q3 - q1
                    lower = q1 - 1.5 * iqr
                    upper = q3 + 1.5 * iqr
                    mask = (self.Xtr[col] < lower) | (self.Xtr[col] > upper)
                    self.outlier_report[col] = int(mask.sum())

            logger.info(f"Outlier report: {self.outlier_report}")

            # Visualization: boxplots (first 3 numeric columns)
            if len(self.num_cols) >= 3:
                first3 = list(self.num_cols[:3])
                plt.figure(figsize=(12, 4))
                self.Xtr[first3].boxplot()
                plt.title('Boxplots (first 3 numeric columns) - Before Outlier Handling', fontsize=12)
                plt.grid(False)
                plt.ylabel('Value')
                plt.tight_layout()
                plt.savefig('outliers_before.png', bbox_inches='tight')
                logger.info("Saved outliers_before.png")
                plt.show(block=True)
                time.sleep(2)
                plt.close('all')

        except Exception:
            e_t, e_m, e_lin = sys.exc_info()
            logger.info(f"error from line no {e_lin.tb_lineno} because {e_m}:")

    def handle_outliers(self):
        try:
            self.Xtr = self.X_train.copy()
            self.Xte = self.X_test.copy()
            self.cap_quantile = 0.05

            # Ensure num_cols is defined
            if not hasattr(self, 'num_cols') or len(self.num_cols) == 0:
                self.num_cols = self.X_train.select_dtypes(include=[np.number]).columns

            if len(self.num_cols) > 0:
                # Quantile capping
                lower_q = (1 - self.cap_quantile) / 2
                upper_q = 1 - lower_q

                caps_lower = self.Xtr[self.num_cols].quantile(lower_q)
                caps_upper = self.Xtr[self.num_cols].quantile(upper_q)

                self.Xtr[self.num_cols] = self.Xtr[self.num_cols].clip(lower=caps_lower, upper=caps_upper, axis=1)
                self.Xte[self.num_cols] = self.Xte[self.num_cols].clip(lower=caps_lower, upper=caps_upper, axis=1)

                self.X_train = self.Xtr.reset_index(drop=True)
                self.X_test = self.Xte.reset_index(drop=True)

                logger.info("Outliers capped by quantiles.")

                # Visualization: boxplots after capping (first 3 numeric columns)
                if len(self.num_cols) >= 3:
                    first3 = list(self.num_cols[:3])
                    plt.figure(figsize=(12, 4))
                    self.Xtr[first3].boxplot()
                    plt.title('Boxplots After Outlier Capping (first 3 numeric columns)', fontsize=12)
                    plt.grid(False)
                    plt.ylabel('Value')
                    plt.tight_layout()
                    plt.savefig('outliers_after.png', bbox_inches='tight')
                    logger.info("Saved outliers_after.png")
                    plt.show(block=True)
                    time.sleep(2)
                    plt.close('all')

        except Exception:
            e_t, e_m, e_lin = sys.exc_info()
            logger.info(f"error from line no {e_lin.tb_lineno} because {e_m}:")

    def filter_methods(self):
        try:
            logger.info("Starting Filter Techniques for Feature Selection.")

            # Combine train and test
            self.df_combined = pd.concat([self.X_train, self.X_test], axis=0)
            num_cols = self.df_combined.select_dtypes(include=[np.number]).columns

            if len(num_cols) > 0:
                # Variance Threshold - remove constant features
                vt_const = VarianceThreshold(threshold=0)
                vt_const.fit(self.df_combined[num_cols])
                non_const = self.df_combined[num_cols].columns[vt_const.get_support()]

                # Variance Threshold - remove quasi-constant features
                if len(non_const) > 0:
                    vt_quasi = VarianceThreshold(threshold=0.01)
                    vt_quasi.fit(self.df_combined[non_const])
                    selected = self.df_combined[non_const].columns[vt_quasi.get_support()]

                    # Additional filter transformations on numeric columns
                    # Reciprocal transformation
                    reciprocal_cols = {}
                    for col in selected:
                        reciprocal_cols[f'Reciprocal_{col}'] = 1 / (self.df_combined[col] + 1e-6)
                    reciprocal_df = pd.DataFrame(reciprocal_cols, index=self.df_combined.index)

                    # Exponential transformation
                    exp_cols = {}
                    for col in selected:
                        exp_cols[f'Exp_{col}'] = np.exp(self.df_combined[col].clip(lower=-10, upper=10))
                    exp_df = pd.DataFrame(exp_cols, index=self.df_combined.index)

                    # Keep selected numeric + transformed columns + all non-numeric
                    df_selected = pd.concat([self.df_combined[selected.tolist()],reciprocal_df,exp_df,self.df_combined.drop(columns=num_cols)],
                                            axis=1)

                    # Split back into train and test
                    n_train = self.X_train.shape[0]
                    self.X_train = df_selected.iloc[:n_train].reset_index(drop=True)
                    self.X_test = df_selected.iloc[n_train:].reset_index(drop=True)
                else:
                    # If no non-const columns, keep original structure
                    n_train = self.X_train.shape[0]
                    self.X_train = self.df_combined.iloc[:n_train].reset_index(drop=True)
                    self.X_test = self.df_combined.iloc[n_train:].reset_index(drop=True)
            else:
                # If no numeric columns, keep original structure
                n_train = self.X_train.shape[0]
                self.X_train = self.df_combined.iloc[:n_train].reset_index(drop=True)
                self.X_test = self.df_combined.iloc[n_train:].reset_index(drop=True)

            logger.info("Filter Techniques Completed Successfully")

        except Exception:
            e_t, e_m, e_lin = sys.exc_info()
            logger.info(f"error from line no {e_lin.tb_lineno} because {e_m}:")

    def hypothesis_testing(self):
        try:
            # Combine train and test
            self.df_combined = pd.concat([self.X_train, self.X_test], axis=0)
            num_cols = self.df_combined.select_dtypes(include=[np.number]).columns
            cat_cols = self.df_combined.select_dtypes(include=['object', 'category']).columns

            # T-test on first numeric column vs 0
            if len(num_cols) > 0:
                sample = self.df_combined[num_cols[0]].dropna()
                if len(sample) > 0:
                    t_value = (sample.mean() - 0) / (sample.std(ddof=1) / np.sqrt(len(sample)))
                    logger.info(f"T-Test value: {t_value}")

            # F-test on first two numeric columns
            if len(num_cols) >= 2:
                g1 = self.df_combined[num_cols[0]].dropna()
                g2 = self.df_combined[num_cols[1]].dropna()
                if len(g1) > 0 and len(g2) > 0:
                    var1 = g1.var(ddof=1)
                    var2 = g2.var(ddof=1)
                    f_value = var1 / var2 if var2 != 0 else np.nan
                    logger.info(f"F-Test value: {f_value}")

            # Chi-square test for first two categorical columns
            if len(cat_cols) >= 2:
                cont = pd.crosstab(self.df_combined[cat_cols[0]], self.df_combined[cat_cols[1]])
                if not cont.empty:
                    chi2, p, dof, expected = chi2_contingency(cont)
                    logger.info(f"Chi-Square value: {chi2}")

            # ANOVA for first three numeric columns
            if len(num_cols) >= 3:
                a = self.df_combined[num_cols[0]].dropna()
                b = self.df_combined[num_cols[1]].dropna()
                c = self.df_combined[num_cols[2]].dropna()
                if len(a) > 0 and len(b) > 0 and len(c) > 0:
                    f_stat, pval = f_oneway(a, b, c)
                    logger.info(f"ANOVA F-statistic: {f_stat}")

            # Mutual Information
            if hasattr(self, 'y_train') and self.y_train is not None:
                target_encoded = LabelEncoder().fit_transform(self.y_train) if self.y_train is not None else np.zeros(len(self.X_train))
                X_mi = self.X_train.select_dtypes(include=[np.number]).fillna(0)
                if X_mi.shape[1] > 0:
                    mi_scores = mutual_info_classif(X_mi, target_encoded, random_state=42)
                    mi_df = pd.DataFrame({'Feature': X_mi.columns, 'Mutual_Information': mi_scores})
                    logger.info(f"Mutual Information Scores:\n{mi_df}")

            logger.info("All Statistical Tests completed.")

        # Visualizations

            # T-test distribution
            if len(num_cols) > 0:
                sample = self.df_combined[num_cols[0]].dropna()
                if len(sample) > 0:
                    plt.figure(figsize=(6, 4))
                    plt.hist(sample, bins=30, density=True, alpha=0.7)
                    plt.title(f"T-Test Distribution ({num_cols[0]})")
                    plt.xlabel(num_cols[0])
                    plt.ylabel('Density')
                    plt.grid(False)
                    plt.tight_layout()
                    plt.savefig('t_test_distribution.png', bbox_inches='tight')
                    logger.info("Saved t_test_distribution.png")
                    plt.show(block=True)
                    time.sleep(2)
                    plt.close('all')

            # F-test comparison
            if len(num_cols) >= 2:
                g1 = self.df_combined[num_cols[0]].dropna()
                g2 = self.df_combined[num_cols[1]].dropna()
                if len(g1) > 0 and len(g2) > 0:
                    plt.figure(figsize=(6, 4))
                    plt.hist(g1, bins=30, alpha=0.6, label=str(num_cols[0]), density=True)
                    plt.hist(g2, bins=30, alpha=0.6, label=str(num_cols[1]), density=True)
                    plt.legend()
                    plt.title("F-Test Variance Comparison")
                    plt.xlabel("Value")
                    plt.ylabel("Density")
                    plt.grid(False)
                    plt.tight_layout()
                    plt.savefig('f_test_comparison.png', bbox_inches='tight')
                    logger.info("Saved f_test_comparison.png")
                    plt.show(block=True)
                    time.sleep(2)
                    plt.close('all')

            # Chi-square contingency heatmap
            if len(cat_cols) >= 2:
                cont = pd.crosstab(self.df_combined[cat_cols[0]], self.df_combined[cat_cols[1]])
                if not cont.empty:
                    plt.figure(figsize=(6, 5))
                    arr = cont.values.astype(float)
                    plt.imshow(arr, interpolation='nearest', aspect='auto')
                    plt.colorbar()
                    plt.xticks(range(arr.shape[1]), cont.columns, rotation=45)
                    plt.yticks(range(arr.shape[0]), cont.index)
                    plt.title('Chi-Square Contingency Table (counts)')
                    for (i, j), val in np.ndenumerate(arr):
                        plt.text(j, i, int(val), ha='center', va='center', color='white' if arr.max() > 0 else 'black', fontsize=8)
                    plt.tight_layout()
                    plt.savefig('chi2_contingency.png', bbox_inches='tight')
                    logger.info("Saved chi2_contingency.png")
                    plt.show(block=True)
                    time.sleep(2)
                    plt.close('all')

            # ANOVA group comparison
            if len(num_cols) >= 3:
                a = self.df_combined[num_cols[0]].dropna()
                b = self.df_combined[num_cols[1]].dropna()
                c = self.df_combined[num_cols[2]].dropna()
                if len(a) > 0 and len(b) > 0 and len(c) > 0:
                    plt.figure(figsize=(6, 4))
                    plt.hist(a, bins=30, alpha=0.5, density=True, label=str(num_cols[0]))
                    plt.hist(b, bins=30, alpha=0.5, density=True, label=str(num_cols[1]))
                    plt.hist(c, bins=30, alpha=0.5, density=True, label=str(num_cols[2]))
                    plt.legend()
                    plt.title('ANOVA Group Comparison')
                    plt.xlabel('Value')
                    plt.ylabel('Density')
                    plt.grid(False)
                    plt.tight_layout()
                    plt.savefig('anova_groups.png', bbox_inches='tight')
                    logger.info("Saved anova_groups.png")
                    plt.show(block=True)
                    time.sleep(2)
                    plt.close('all')

            # Mutual information bar chart
            if hasattr(self, 'y_train') and self.y_train is not None:
                target_encoded = LabelEncoder().fit_transform(self.y_train) if self.y_train is not None else np.zeros(len(self.X_train))
                X_mi = self.X_train.select_dtypes(include=[np.number]).fillna(0)
                if X_mi.shape[1] > 0:
                    mi_scores = mutual_info_classif(X_mi, target_encoded, random_state=42)
                    mi_df = pd.DataFrame({'Feature': X_mi.columns, 'Mutual_Information': mi_scores})
                    plt.figure(figsize=(6, max(4, 0.25 * X_mi.shape[1])))
                    ordered = mi_df.sort_values(by='Mutual_Information', ascending=True)
                    plt.barh(ordered['Feature'], ordered['Mutual_Information'])
                    plt.title('Mutual Information Scores')
                    plt.xlabel('Mutual Information')
                    plt.tight_layout()
                    plt.savefig('mutual_info.png', bbox_inches='tight')
                    logger.info("Saved mutual_info.png")
                    plt.show(block=True)
                    time.sleep(2)
                    plt.close('all')

        except Exception:
            e_t, e_m, e_lin = sys.exc_info()
            logger.info(f"error from line no {e_lin.tb_lineno} because {e_m}:")

    def merge_data(self):
        try:
            # Merge numeric and categorical columns
            self.X_train_num = self.X_train.select_dtypes(include=[np.number])
            self.X_train_cat = self.X_train.select_dtypes(exclude=[np.number])
            self.X_test_num = self.X_test.select_dtypes(include=[np.number])
            self.X_test_cat = self.X_test.select_dtypes(exclude=[np.number])

            self.training_data = pd.concat([self.X_train_num, self.X_train_cat], axis=1)
            self.testing_data = pd.concat([self.X_test_num, self.X_test_cat], axis=1)

            logger.info(f"Training_data shape : {self.training_data.shape}")
            logger.info(f"Testing_data shape : {self.testing_data.shape}")
        except Exception:
            er_ty, er_msg, er_lin = sys.exc_info()
            logger.info(f'Issue is : {er_lin.tb_lineno} : due to : {er_msg}')

    def data_balancing(self):
        try:
            logger.info("Before Balancing")

            # Ensure numeric features
            self.training_data = self.training_data.apply(pd.to_numeric, errors='coerce').fillna(0)

            # Ensure labels numeric
            self.y_train = LabelEncoder().fit_transform(self.y_train.astype(str))

            # Apply SMOTE
            sm = SMOTE(random_state=42)
            self.training_data_res, self.y_train_res = sm.fit_resample(self.training_data, self.y_train)

            logger.info("After Balancing")

        except Exception:
            e_t, e_m, e_lin = sys.exc_info()
            logger.info(f"error from line no {e_lin.tb_lineno} because {e_m}:")

    def feature_scalling(self):
        try:
            logger.info("Before Scaling")

            # Ensure numeric
            self.training_data_res = self.training_data_res.apply(pd.to_numeric, errors='coerce').fillna(0)
            self.testing_data = self.testing_data.apply(pd.to_numeric, errors='coerce').fillna(0)

            # Standard scaling
            sc = StandardScaler()
            sc.fit(self.training_data_res)
            self.training_data_res_t = sc.transform(self.training_data_res)
            self.testing_data_t = sc.transform(self.testing_data)

            # Save scaler
            with open('standard_scaler.pkl', 'wb') as t:
                pickle.dump(sc, t)

            # Store scaled data
            self.X_train_scaled = self.training_data_res_t
            self.y_train_bal = self.y_train_res
            self.X_test_scaled = self.testing_data_t
            self.y_test_enc = self.y_test

            logger.info("Feature scaling completed.")

        except Exception:
            e_t, e_m, e_lin = sys.exc_info()
            logger.info(f"error from line no {e_lin.tb_lineno} because {e_m}:")

    def train_models(self):
        try:
     # Prepare arrays
            self.Xtr = pd.DataFrame(self.training_data_res_t).apply(pd.to_numeric, errors='coerce').fillna(0)
            self.ytr = np.asarray(self.y_train_res)
            self.Xte = pd.DataFrame(self.testing_data_t).apply(pd.to_numeric, errors='coerce').fillna(0)
            self.yte = np.asarray(self.y_test)

            logger.info("Starting model training process...")

            # Define models
            self.models = {
                'KNN': KNeighborsClassifier(n_neighbors=5),
                'NaiveBayes': GaussianNB(),
                'LogisticRegression': LogisticRegression(max_iter=1000, random_state=42),
                'DecisionTree': DecisionTreeClassifier(random_state=42),
                'RandomForest': RandomForestClassifier(n_estimators=200, random_state=42),
                'AdaBoost': AdaBoostClassifier(n_estimators=200, random_state=42),
                'GradientBoosting': GradientBoostingClassifier(n_estimators=200, random_state=42),
                'SVM': SVC(probability=True, kernel='rbf', gamma='scale', random_state=42)}

        # XGBoost inclusion
            try:
                self.models['XGBoost'] = xgb.XGBClassifier(use_label_encoder=False, eval_metric='logloss', n_estimators=200, random_state=42)
            except:
                logger.info("XGBoost not available, skipping...")

            self.results = {}

            # Train all models
            for name, model in self.models.items():
                logger.info(f"Training {name} ...")
                model.fit(self.Xtr, self.ytr)
                preds = model.predict(self.Xte)

                # Predict probabilities (works for all models with predict_proba)
                probs = model.predict_proba(self.Xte)[:, 1] if "predict_proba" in dir(model) and model.predict_proba(self.Xte).shape[1] >= 2 else None

                # Metrics
                acc = accuracy_score(self.yte, preds)
                auc_val = roc_auc_score(self.yte, probs) if probs is not None else None
                cr = classification_report(self.yte, preds, output_dict=True)

                # Store results
                self.results[name] = {'accuracy': float(acc),'auc': float(auc_val) if auc_val is not None else None, 'report': cr,'model': model}

                logger.info(f"{name} -> Accuracy: {acc:.4f} | AUC: {auc_val if auc_val is not None else 'n/a'}")

            self.model_results = self.results
            logger.info("All models trained successfully.")
            return self.results

        except Exception:
            e_t, e_m, e_lin = sys.exc_info()
            logger.info(f"error from line no {e_lin.tb_lineno} because {e_m}:")

    def best_model(self):
        try:
            logger.info("Selecting the best model...")

            # Convert model_results dict to DataFrame
            df_res = pd.DataFrame([{'Model': name, 'AUC': res.get('auc') or 0, 'Accuracy': res.get('accuracy') or 0}
                                    for name, res in self.model_results.items()])
            df_res[['AUC', 'Accuracy']] = df_res[['AUC', 'Accuracy']].apply(pd.to_numeric, errors='coerce').fillna(0)

            # Select best model by AUC, then Accuracy
            best_name = df_res.sort_values(['AUC', 'Accuracy'], ascending=False).iloc[0]['Model']
            best_model_obj = self.model_results[best_name]['model']
            self.best_model_obj = best_model_obj

            logger.info(f"Best model: {best_name}")

            # Predict
            preds = best_model_obj.predict(self.Xte)
            probs = best_model_obj.predict_proba(self.Xte)[:, 1] if ("predict_proba" in dir(best_model_obj) and
                    best_model_obj.predict_proba(self.Xte).shape[1] >= 2) else None

            # Metrics
            acc_test = accuracy_score(self.yte, preds)
            auc_test = roc_auc_score(self.yte, probs) if probs is not None else None
            cm = confusion_matrix(self.yte, preds)
            cr = classification_report(self.yte, preds)

            logger.info(f"Test Accuracy: {acc_test:.4f}")
            logger.info(f"Test AUC: {auc_test if auc_test is not None else 'N/A'}")
            logger.info(f"Confusion Matrix:\n{cm}")
            logger.info(f"Classification Report:\n{cr}")

            # ROC Curve
            if probs is not None:
                plt.figure(figsize=(6, 5))
                if probs.ndim == 1:
                    fpr, tpr, _ = roc_curve(self.yte, probs)
                    plt.plot(fpr, tpr, lw=2, label=f'ROC curve (AUC = {auc(fpr, tpr):.3f})')
                    plt.plot([0, 1], [0, 1], linestyle='--')
                    plt.xlabel('False Positive Rate')
                    plt.ylabel('True Positive Rate')
                    plt.title(f'ROC Curve - {best_name}')
                    plt.legend(loc="lower right")
                    plt.grid(False)
                    plt.tight_layout()
                    plt.savefig('roc_best_model.png', bbox_inches='tight')
                    logger.info("Saved roc_best_model.png")
                    plt.show(block=True)
                    time.sleep(2)
                    plt.close('all')
                else:
                    from sklearn.preprocessing import label_binarize
                    y_bin = label_binarize(self.yte, classes=np.unique(self.yte))
                    for i in range(probs.shape[1]):
                        fpr, tpr, _ = roc_curve(y_bin[:, i], probs[:, i])
                        plt.plot(fpr, tpr, lw=1, label=f'Class {i} (AUC={auc(fpr, tpr):.2f})')
                    plt.plot([0, 1], [0, 1], linestyle='--')
                    plt.xlabel('False Positive Rate')
                    plt.ylabel('True Positive Rate')
                    plt.title(f'Multi-class ROC - {best_name}')
                    plt.legend(loc="lower right", fontsize='small')
                    plt.grid(False)
                    plt.tight_layout()
                    plt.savefig('roc_best_model_multi.png', bbox_inches='tight')
                    logger.info("Saved roc_best_model_multi.png")
                    plt.show(block=True)
                    time.sleep(2)
                    plt.close('all')

            # Save best model
            with open(f"{best_name}_best.pkl", "wb") as f:
                pickle.dump(best_model_obj, f)

            logger.info("Best model saved.")

        except Exception:
            e_t, e_m, e_lin = sys.exc_info()
            logger.info(f"error from line no {e_lin.tb_lineno} because {e_m}:")

    def hyperparameter_tuning(self):
        try:
            logger.info("Starting hyperparameter tuning for RandomForest...")

            # Use scaled and balanced data directly
            X_train = self.X_train_scaled
            y_train = self.y_train_bal
            X_test = self.X_test_scaled
            y_test = self.y_test_enc

            # Hyperparameter grid
            param_grid = {'n_estimators': [100, 200],'max_depth': [6, 10, None],'min_samples_split': [2, 5]}

            # Grid search
            rf = RandomForestClassifier(random_state=42)
            grid = GridSearchCV(rf, param_grid=param_grid, cv=3, scoring='roc_auc_ovr', n_jobs=-1)
            grid.fit(X_train, y_train)

            # Get best parameters
            best_params = grid.best_params_
            logger.info(f"Tuned RandomForest Best Parameters: {best_params}")
            best_rf = RandomForestClassifier(**best_params, random_state=42)
            best_rf.fit(X_train, y_train)

            # Predictions
            preds = best_rf.predict(X_test)
            probs = best_rf.predict_proba(X_test) if "predict_proba" in dir(best_rf) else None

            # Metrics
            acc_test = accuracy_score(y_test, preds)
            if probs is not None:
                if probs.shape[1] == 2:
                    auc_test = roc_auc_score(y_test, probs[:, 1])
                else:
                    auc_test = roc_auc_score(y_test, probs, multi_class='ovr', average='macro')
            else:
                auc_test = None

            logger.info(f"Tuned RF Test Accuracy: {acc_test:.4f} | Test AUC: {auc_test if auc_test is not None else 'N/A'}")

            # Confusion and report
            cm = confusion_matrix(y_test, preds)
            cr = classification_report(y_test, preds)
            logger.info(f"Confusion Matrix:\n{cm}")
            logger.info(f"Classification Report:\n{cr}")

            # ROC Curve
            if probs is not None:
                plt.figure(figsize=(6, 5))
                if probs.ndim == 1 or probs.shape[1] == 2:
                    prob_plot = probs[:, 1] if probs.ndim > 1 else probs
                    fpr, tpr, _ = roc_curve(y_test, prob_plot)
                    plt.plot(fpr, tpr, lw=2, label=f'ROC curve (AUC = {auc(fpr, tpr):.3f})')
                else:
                    from sklearn.preprocessing import label_binarize
                    y_bin = label_binarize(y_test, classes=np.unique(y_test))
                    for i in range(probs.shape[1]):
                        fpr, tpr, _ = roc_curve(y_bin[:, i], probs[:, i])
                        plt.plot(fpr, tpr, lw=1, label=f'Class {i} (AUC={auc(fpr, tpr):.2f})')
                plt.plot([0, 1], [0, 1], linestyle='--', color='gray', lw=1)
                plt.xlabel('False Positive Rate')
                plt.ylabel('True Positive Rate')
                plt.title('ROC Curve - Tuned Random Forest')
                plt.legend(loc="lower right", fontsize='small')
                plt.grid(False)
                plt.tight_layout()
                plt.savefig('roc_tuned_rf.png', bbox_inches='tight')
                logger.info("ROC curve plotted and saved as roc_tuned_rf.png")
                plt.show(block=True)
                time.sleep(2)
                plt.close('all')

            # Save tuned model
            with open('best_random_forest.pkl', 'wb') as f:
                pickle.dump(best_rf, f)
            logger.info("Hyperparameter tuning completed and best RandomForest model saved.")

        except Exception:
            e_t, e_m, e_lin = sys.exc_info()
            logger.info(f"Issue is : {e_lin.tb_lineno} : due to : {e_m}")



if __name__ == '__main__':
    try:

        # Update path to match your file location
        path = r'Telco_Data_With_Tax_Gateway_main.csv'
        obj = STOCK_MARKET(path)
        obj.load_data()
        obj.splitting_data()
        obj.handle_missing_values()
        obj.encode_categorical()
        obj.variable_transformations()
        obj.find_outliers()
        obj.handle_outliers()
        obj.filter_methods()
        obj.hypothesis_testing()
        obj.merge_data()
        obj.data_balancing()
        obj.feature_scalling()
        obj.train_models()
        obj.best_model()
        obj.hyperparameter_tuning()
    except Exception:
        e_t, e_m, e_lin = sys.exc_info()
        logger.info(f"error from line no {e_lin.tb_lineno} because {e_m}:")
<<<<<<< HEAD
>>>>>>> 2a5059e1 (Initial upload for Customer SIM Churn Prediction project)
=======
>>>>>>> 60fde6a5 (Initial upload for Customer SIM Churn Prediction project)
