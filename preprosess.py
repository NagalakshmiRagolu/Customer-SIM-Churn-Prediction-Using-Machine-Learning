<<<<<<< HEAD
<<<<<<< HEAD
import pandas as pd
import pickle
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.compose import ColumnTransformer
import sys

def create_pipeline(df_path, logger):
    try:
        # Load dataset
        df = pd.read_csv(df_path)

        categorical_cols = ['gender', 'Partner', 'Dependents', 'PhoneService', 'MultipleLines',
                            'InternetService', 'OnlineSecurity', 'OnlineBackup', 'DeviceProtection',
                            'TechSupport', 'StreamingTV', 'StreamingMovies', 'Contract',
                            'PaperlessBilling', 'PaymentMethod']

        numeric_cols = ['SeniorCitizen', 'tenure', 'MonthlyCharges', 'TotalCharges']

        # Drop target and ID columns
        X_train = df.drop(columns=['Churn', 'customerID'])

        # Define preprocessing pipeline
        preprocessing_objects = ColumnTransformer(
            transformers=[
                ('num', StandardScaler(), numeric_cols),
                ('cat', OneHotEncoder(handle_unknown='ignore'), categorical_cols)
            ]
        )

        # Fit the pipeline
        preprocessing_objects.fit(X_train)

        # Save pipeline
        with open('preprocessing_objects.pkl', 'wb') as f:
            pickle.dump(preprocessing_objects, f)

        logger.info("Preprocessing pipeline saved successfully as 'preprocessing_objects.pkl'!")

    except Exception:
        e_type, e_value, e_trace = sys.exc_info()
        logger.error(f"Error on line {e_trace.tb_lineno}: {e_value}")
=======
=======
>>>>>>> 60fde6a5 (Initial upload for Customer SIM Churn Prediction project)
import pandas as pd
import pickle
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.compose import ColumnTransformer
import sys

def create_pipeline(df_path, logger):
    try:
        # Load dataset
        df = pd.read_csv(df_path)

        categorical_cols = ['gender', 'Partner', 'Dependents', 'PhoneService', 'MultipleLines',
                            'InternetService', 'OnlineSecurity', 'OnlineBackup', 'DeviceProtection',
                            'TechSupport', 'StreamingTV', 'StreamingMovies', 'Contract',
                            'PaperlessBilling', 'PaymentMethod']

        numeric_cols = ['SeniorCitizen', 'tenure', 'MonthlyCharges', 'TotalCharges']

        # Drop target and ID columns
        X_train = df.drop(columns=['Churn', 'customerID'])

        # Define preprocessing pipeline
        preprocessing_objects = ColumnTransformer(
            transformers=[
                ('num', StandardScaler(), numeric_cols),
                ('cat', OneHotEncoder(handle_unknown='ignore'), categorical_cols)
            ]
        )

        # Fit the pipeline
        preprocessing_objects.fit(X_train)

        # Save pipeline
        with open('preprocessing_objects.pkl', 'wb') as f:
            pickle.dump(preprocessing_objects, f)

        logger.info("Preprocessing pipeline saved successfully as 'preprocessing_objects.pkl'!")

    except Exception:
        e_type, e_value, e_trace = sys.exc_info()
        logger.error(f"Error on line {e_trace.tb_lineno}: {e_value}")
<<<<<<< HEAD
>>>>>>> 2a5059e1 (Initial upload for Customer SIM Churn Prediction project)
=======
>>>>>>> 60fde6a5 (Initial upload for Customer SIM Churn Prediction project)
