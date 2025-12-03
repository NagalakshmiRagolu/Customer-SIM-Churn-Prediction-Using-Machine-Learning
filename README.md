# 📉 Customer Retention Prediction System

This project is a **Customer Retention Prediction System** for a telecom dataset that processes customer data, performs feature engineering and statistical analysis, and trains multiple machine learning models to predict customer churn. It covers data preprocessing, handling missing values, outlier treatment, feature scaling, model training, evaluation, and hyperparameter tuning.

---

## 📌 Table of Contents

- [Project Overview](#-project-overview)  
- [Dataset](#-dataset)  
- [Key Features](#-key-features)  
- [Concepts & Terminology](#-concepts--terminology)  
- [Models Implemented](#-models-implemented)  
- [Results Summary](#-results-summary)  
- [Model Evaluation Metrics](#-model-evaluation-metrics)  
- [Project Structure](#-project-structure)  
- [How to Run](#-how-to-run)  
- [Tech Stack & Libraries](#-tech-stack--libraries)  
- [Future Work](#-future-work)  
- [License](#-license)  
- [Author](#-author)  

---

## 🧾 Project Overview

The system predicts whether a telecom customer is likely to **churn** (leave the service) based on demographic information, service usage, and billing details.  
It loads the raw customer dataset, cleans and transforms the variables, handles class imbalance, and trains several machine learning models to find the best churn predictor.

---

## 🧺 Dataset

This project uses a **Telco Customer dataset**:  
`Telco_Data_With_Tax_Gateway_main.csv`

Typical features include:

- **customerID** – Unique customer identifier  
- **gender**, **SeniorCitizen**, **Partner**, **Dependents**  
- **PhoneService**, **InternetService**, **Contract**, **PaymentMethod**, etc.  
- **MonthlyCharges**, **TotalCharges**, **tenure** (months with the company)  
- **Churn** – Target variable (Yes/No), indicating whether the customer left the service  

You can place the dataset file in the project root or adjust the path as needed in `Main.py`.

---

## ⭐ Key Features

1. **Data Loading & Cleaning**  
2. **Train–Test Splitting**  
3. **Missing Value Imputation** (e.g., filling or dropping missing `TotalCharges`)  
4. **Encoding Categorical Variables** (label/one‑hot encoding)  
5. **Variable Transformations** (log/Box‑Cox where required)  
6. **Outlier Detection & Treatment** (e.g., for `MonthlyCharges`, `tenure`)  
7. **Feature Selection (Filter Methods)** – correlation, mutual information, etc.  
8. **Statistical Analysis & Hypothesis Testing**  
9. **Data Balancing** – handling class imbalance in `Churn` (e.g., oversampling)  
10. **Feature Scaling** – standardization/normalization for numerical variables  

---

## 📚 Concepts & Terminology

- **Customer Churn**: When a customer stops using the company’s services (here, `Churn = Yes`).  
- **Feature Engineering**: Creating or transforming variables (features) to improve model performance (e.g., tenure groups, contract type flags).  
- **Encoding Categorical Variables**: Converting text categories (like `Contract`, `InternetService`) into numeric form for machine learning algorithms.  
- **Outlier Treatment**: Identifying and handling extreme values (using IQR, z‑score, or capping) that can distort model training.  
- **Class Imbalance**: When one class (e.g., `Churn = No`) significantly outnumbers the other (`Churn = Yes`), which can bias models.  
- **Feature Scaling**: Bringing numerical features to a similar scale (e.g., using **StandardScaler** or **MinMaxScaler**) so that distance‑based models like KNN and SVM work better.  
- **AUC (Area Under ROC Curve)**: Measures how well the model distinguishes between churners and non‑churners; higher is better.  

---

## 🤖 Models Implemented

The project trains and compares several classification models:

| Model              | Description                         |
|--------------------|-------------------------------------|
| **KNN**            | K‑Nearest Neighbors                 |
| **NaiveBayes**     | Gaussian Naive Bayes                |
| **LogisticRegression** | Logistic Regression             |
| **DecisionTree**   | Decision Tree Classifier            |
| **RandomForest**   | Random Forest Classifier            |
| **AdaBoost**       | AdaBoost Classifier                 |
| **GradientBoosting** | Gradient Boosting Classifier      |
| **SVM**            | Support Vector Classifier (RBF)     |
| **XGBoost**        | Extreme Gradient Boosting (if available) |

- All trained models are saved in the `models/` folder.  
- The **best model** (by AUC/Accuracy) is saved as: `models/best_model.pkl`  
- Hyperparameter‑tuned RandomForest is saved as: `best_random_forest.pkl`  

---

## 📊 Results Summary

> Sample summary table (update with your actual metrics if they differ):

| Model              | Accuracy | AUC  | Notes                         |
|--------------------|----------|------|-------------------------------|
| **KNN**            | 0.85     | 0.91 | Basic K‑Nearest Neighbors     |
| **NaiveBayes**     | 0.82     | 0.88 | Gaussian NB                   |
| **LogisticRegression** | 0.87 | 0.92 | Linear baseline model         |
| **DecisionTree**   | 0.86     | 0.90 | Default parameters            |
| **RandomForest**   | 0.90     | 0.95 | Ensemble tree‑based model     |
| **AdaBoost**       | 0.89     | 0.93 | Boosting                      |
| **GradientBoosting** | 0.90   | 0.94 | Boosting                      |
| **SVM**            | 0.88     | 0.92 | RBF kernel                    |
| **XGBoost**        | 0.91     | 0.96 | Best performing model         |

- **Best Model:** **XGBoost**  
  - Saved as: `models/best_model.pkl`  
- **Tuned RandomForest:**  
  - Saved as: `best_random_forest.pkl`  

---

## 🧮 Model Evaluation Metrics

For each model, the system can compute:

- **Accuracy** – Overall percentage of correct predictions  
- **AUC (ROC AUC)** – Discrimination ability between churn and non‑churn  
- **Confusion Matrix** – Breakdown of TP, FP, TN, FN  
- **Classification Report** – Precision, recall, F1‑score per class  
- **ROC Curves** – ROC plots for all models and tuned RandomForest  

Plots such as ROC curves, outlier visualizations, and feature importance can be saved as image files (e.g., `outliers_before.png`, `mutual_info.png`, etc.).

---

## 📁 Project Structure

You can organize the project as follows (adapt to your repo):

.
├── data/
│ └── Telco_Data_With_Tax_Gateway_main.csv
├── models/
│ ├── best_model.pkl
│ ├── best_random_forest.pkl
│ └── other_saved_models.pkl
├── logs/
│ └── application_logs.log
├── plots/
│ ├── outliers_before.png
│ ├── outliers_after.png
│ ├── mutual_info.png
│ └── roc_curves.png
├── src/
│ ├── Main.py
│ ├── data_preprocessing.py
│ ├── feature_engineering.py
│ ├── model_training.py
│ ├── model_evaluation.py
│ └── log_code.py
├── requirements.txt
└── README.md

text

---

## ▶️ How to Run

1️⃣ **Clone the repository**

git clone https://github.com/<your-username>/<your-churn-repo>.git
cd <your-churn-repo>

text

2️⃣ **Install dependencies**

pip install -r requirements.txt

text

3️⃣ **Update dataset path (if needed)**

In `Main.py`, set the correct path to your dataset:

path = r"Telco_Data_With_Tax_Gateway_main.csv"

text

4️⃣ **Run the main script**

python Main.py

text

After running:

- Trained models will be saved in the `models/` folder.  
- Best model will be stored as `models/best_model.pkl`.  
- Tuned RandomForest will be stored as `best_random_forest.pkl`.  
- Plots and logs will be saved in their respective folders as configured (e.g., via `log_code.py`).

---

## 🛠️ Tech Stack & Libraries

- **Python** – Core language for data processing and modeling  

### Data & Utilities

- **Pandas** – Loading and manipulating tabular telecom data  
- **NumPy** – Numerical operations and array handling  

### Machine Learning

- **scikit‑learn** – Models such as:
  - **KNeighborsClassifier**
  - **GaussianNB**
  - **LogisticRegression**
  - **DecisionTreeClassifier**
  - **RandomForestClassifier**
  - **AdaBoostClassifier**
  - **GradientBoostingClassifier**
  - **SVC** (for SVM with RBF kernel)
- **XGBoost** (if installed) – **XGBClassifier** for high‑performance gradient boosting  

### Visualization & Logging

- **Matplotlib** / **Seaborn** – Plotting distributions, outliers, correlations, ROC curves  
- **logging** (Python standard library) – Custom logging via `log_code.py`  

---

## 🔮 Future Work

- Add **SHAP / LIME** explanations for model interpretability (why a customer is predicted to churn).  
- Build a **web dashboard** (Streamlit/Flask/FastAPI) for interactive predictions.  
- Automate periodic retraining with new customer data.  
- Integrate with CRM tools or alert systems to trigger retention actions for high‑risk customers.  

---

## 📄 License

This project is licensed under the **MIT License**.  
You are free to use, modify, and distribute the code with proper attribution and inclusion of the license file.

---

## 👩‍💻 Author

**Name**: Nagalakshmi Ragolu  
**Education**: B.Tech – Information Technology  
**Email**: nagalakshmiragolu@gmail.com  
**LinkedIn**: https://www.linkedin.com/in/ragolu-nagalakshmi-71587a22
