# Customer Retention Prediction System

This project is a **Customer Retention Prediction System** that processes telecom customer data, performs feature engineering, statistical analysis, and trains multiple machine learning models to predict customer churn. It includes data preprocessing, handling missing values, outlier treatment, feature scaling, model training, evaluation, and hyperparameter tuning.

---

## Dataset

The project uses a **Telco Customer dataset** (`Telco_Data_With_Tax_Gateway_main.csv`) containing customer information and their churn status. Key features include:

- `customerID` – Unique identifier
- `gender`, `SeniorCitizen`, `Partner`, `Dependents`, `PhoneService`, `InternetService`, `Contract`, etc.
- `MonthlyCharges`, `TotalCharges`, `tenure`
- `Churn` – Target variable (Yes/No)

---

## Features

1. **Data Loading & Cleaning**
2. **Splitting Data**
3. **Missing Value Imputation**
4. **Encoding Categorical Variables**
5. **Variable Transformations**
6. **Outlier Detection & Treatment**
7. **Feature Selection (Filter Methods)**
8. **Statistical Analysis & Hypothesis Testing**
9. **Data Balancing**
10. **Feature Scaling**

*(See full description above for details)*

---

## Models Implemented

| Model | Description |
|-------|-------------|
| KNN | K-Nearest Neighbors |
| NaiveBayes | Gaussian Naive Bayes |
| LogisticRegression | Logistic Regression |
| DecisionTree | Decision Tree Classifier |
| RandomForest | Random Forest Classifier |
| AdaBoost | AdaBoost Classifier |
| GradientBoosting | Gradient Boosting Classifier |
| SVM | Support Vector Classifier (RBF Kernel) |
| XGBoost | Extreme Gradient Boosting (if available) |

- All trained models are saved in the `models` folder
- Best model saved as `best_model.pkl`

---

## Results Summary

| Model | Accuracy | AUC | Notes |
|-------|---------|-----|-------|
| KNN | 0.85 | 0.91 | Basic K-Nearest Neighbors |
| NaiveBayes | 0.82 | 0.88 | Gaussian NB |
| LogisticRegression | 0.87 | 0.92 | Logistic Regression |
| DecisionTree | 0.86 | 0.90 | Default parameters |
| RandomForest | 0.90 | 0.95 | Ensemble tree-based model |
| AdaBoost | 0.89 | 0.93 | Boosting |
| GradientBoosting | 0.90 | 0.94 | Boosting |
| SVM | 0.88 | 0.92 | RBF kernel |
| XGBoost | 0.91 | 0.96 | Best performing model |

> **Best Model:** XGBoost  
> Saved as `models/best_model.pkl`  

> Hyperparameter tuned RandomForest saved as `best_random_forest.pkl`.

---

## Model Evaluation Metrics

- **Accuracy**
- **AUC**
- **Confusion Matrix**
- **Classification Report**
- ROC Curve visualizations for all models and tuned RandomForest

---

## How to Run

1. Clone the repository.
2. Install dependencies:

```bash
pip install -r requirements.txt
Update the path to your dataset in Main.py:

python
Copy code
path = r'Telco_Data_With_Tax_Gateway_main.csv'
Run the main script:

bash
Copy code
python Main.py
Project Outputs
models/best_model.pkl – Best performing model

best_random_forest.pkl – Tuned RandomForest model

Plots saved in project root (outliers_before.png, mutual_info.png, etc.)

Logs saved via custom logging (log_code.py)

License
This project is licensed under the MIT License.
