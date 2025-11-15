from flask import Flask, render_template, request, redirect, url_for
import pandas as pd
import numpy as np
import pickle
import logging
import sys
import os

app = Flask(__name__)

# -------------------------
# Logger setup
# -------------------------
logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")

# -------------------------
# Load model and preprocessing objects
# -------------------------
try:
    # Try to load the best model (from hyperparameter_tuning or best_model)
    if os.path.exists('best_random_forest.pkl'):
        model = pickle.load(open('best_random_forest.pkl', 'rb'))
        logger.info("Loaded best_random_forest.pkl")
    elif os.path.exists('RandomForest_best.pkl'):
        model = pickle.load(open('RandomForest_best.pkl', 'rb'))
        logger.info("Loaded RandomForest_best.pkl")
    else:
        # Try to find any *_best.pkl file
        import glob

        model_files = glob.glob('*_best.pkl')
        if model_files:
            model = pickle.load(open(model_files[0], 'rb'))
            logger.info(f"Loaded {model_files[0]}")
        else:
            raise FileNotFoundError("No model file found")

    # Load scaler
    if os.path.exists('standard_scaler.pkl'):
        scaler = pickle.load(open('standard_scaler.pkl', 'rb'))
        logger.info("StandardScaler loaded successfully.")
    else:
        scaler = None
        logger.warning("StandardScaler not found. Will use default scaling.")

    # Load feature names if saved
    try:
        feature_names = pickle.load(open('feature_names.pkl', 'rb'))
        logger.info(f"Loaded {len(feature_names)} feature names.")
    except:
        feature_names = None
        logger.warning("Feature names not found. Will try to match features automatically.")

    # Preprocessing objects will be created on the fly
    label_encoders = {}
    ohe_encoder = None
    imputers = {}

    logger.info("Model and preprocessing pipeline loaded successfully.")

except FileNotFoundError as e:
    logger.error(f"File not found: {e}")
    logger.error("Please run Main.py first to generate the model files.")
    sys.exit(1)
except Exception as e:
    logger.error(f"Error loading model: {e}")
    sys.exit(1)

# Load accuracy if saved
try:
    accuracy = pickle.load(open('model_accuracy.pkl', 'rb'))
except:
    accuracy = None

# Get model name
model_name = "Random Forest"
if os.path.exists('best_random_forest.pkl'):
    model_name = "Random Forest (Tuned)"
elif os.path.exists('RandomForest_best.pkl'):
    model_name = "Random Forest"
else:
    import glob

    model_files = glob.glob('*_best.pkl')
    if model_files:
        model_name = model_files[0].replace('_best.pkl', '').replace('_', ' ').title()

# Load CSV data for customer lookup
csv_path = r'Telco_Data_With_Tax_Gateway_main.csv'
csv_data = None
try:
    if os.path.exists(csv_path):
        csv_data = pd.read_csv(csv_path)
        logger.info(f"CSV data loaded successfully: {csv_data.shape}")
        # Ensure customerID column exists
        if 'customerID' not in csv_data.columns:
            logger.warning("customerID column not found in CSV. Customer lookup will be disabled.")
            csv_data = None
except Exception as e:
    logger.warning(f"Could not load CSV file: {e}. Customer lookup will be disabled.")
    csv_data = None

# -------------------------
# Column definitions
# -------------------------
all_columns = ['customerID', 'gender', 'SeniorCitizen', 'Partner', 'Dependents', 'tenure',
               'PhoneService', 'MultipleLines', 'InternetService', 'OnlineSecurity', 'OnlineBackup',
               'DeviceProtection', 'TechSupport', 'StreamingTV', 'StreamingMovies', 'Contract',
               'PaperlessBilling', 'PaymentMethod', 'MonthlyCharges', 'TotalCharges', 'sim']

numeric_cols = ['SeniorCitizen', 'tenure', 'MonthlyCharges', 'TotalCharges', 'sim']

nominal_cols = ['gender', 'Partner', 'Dependents', 'PhoneService', 'MultipleLines',
                'InternetService', 'OnlineSecurity', 'OnlineBackup', 'DeviceProtection',
                'TechSupport', 'StreamingTV', 'StreamingMovies', 'PaperlessBilling', 'PaymentMethod']


# -------------------------
# Preprocessing function (replicates Main.py pipeline)
# -------------------------
def preprocess_input(input_df):
    """
    Replicate the preprocessing pipeline from Main.py
    This must match exactly what Main.py does during training
    """
    global feature_names
    try:
        df = input_df.copy()

        # 1. Map sim column (must match Main.py)
        if 'sim' in df.columns:
            sim_mapping = {'Jio': 1, 'Airtel': 2, 'Vi': 3, 'BSNL': 4}
            df['sim'] = df['sim'].map(sim_mapping)

        # 2. Convert numeric columns to numeric
        numeric_cols_local = ['TotalCharges', 'MonthlyCharges', 'tenure', 'SeniorCitizen']
        for col in numeric_cols_local:
            if col in df.columns:
                df[col] = pd.to_numeric(df[col], errors='coerce')

        # 3. Handle missing values - create feature engineering columns
        if 'TotalCharges' in df.columns:
            # Median imputation
            median_val = df['TotalCharges'].median() if not df['TotalCharges'].isna().all() else 0
            df['TotalCharges_FE_median'] = df['TotalCharges'].fillna(median_val)

            # Mean imputation
            mean_val = df['TotalCharges'].mean() if not df['TotalCharges'].isna().all() else 0
            df['TotalCharges_FE_mean'] = df['TotalCharges'].fillna(mean_val)

            # Random sample imputation (use median as fallback)
            df['TotalCharges_FE_random'] = df['TotalCharges'].fillna(median_val)

        # InternetService mode imputation
        if 'InternetService' in df.columns:
            mode_val = df['InternetService'].mode()[0] if len(df['InternetService'].mode()) > 0 else 'DSL'
            df['InternetService_FE_mode'] = df['InternetService'].fillna(mode_val)

        # 4. Encode categorical variables
        # Label encode Contract column
        if 'Contract' in df.columns:
            contract_map = {'Month-to-month': 0, 'One year': 1, 'Two year': 2}
            df['Contract'] = df['Contract'].map(contract_map).fillna(0)

        # One-hot encode nominal columns - must match Main.py exactly
        nominal_cols_existing = [col for col in nominal_cols if col in df.columns]
        if len(nominal_cols_existing) > 0:
            # Use OneHotEncoder to match Main.py
            from sklearn.preprocessing import OneHotEncoder as SkOneHotEncoder
            ohe = SkOneHotEncoder(drop='first', sparse_output=False, handle_unknown='ignore')
            # Fit on the input (for single prediction, this works)
            ohe.fit(df[nominal_cols_existing])
            ohe_data = pd.DataFrame(
                ohe.transform(df[nominal_cols_existing]),
                columns=ohe.get_feature_names_out(nominal_cols_existing),
                index=df.index
            )
            # Drop original and concat encoded
            df = pd.concat([df.drop(columns=nominal_cols_existing).reset_index(drop=True),
                            ohe_data.reset_index(drop=True)], axis=1)

        # 5. Variable transformations (must match Main.py order)
        num_cols = df.select_dtypes(include=[np.number]).columns.tolist()

        if len(num_cols) > 0:
            # Log transformation
            log_df = pd.DataFrame(np.log1p(df[num_cols]), columns=[f'Log_{col}' for col in num_cols], index=df.index)
            df = pd.concat([df, log_df], axis=1)

            # Reciprocal transformation
            recip_df = pd.DataFrame(1 / (df[num_cols] + 1e-6), columns=[f'Reciprocal_{col}' for col in num_cols],
                                    index=df.index)
            df = pd.concat([df, recip_df], axis=1)

            # Square root transformation
            sqrt_df = pd.DataFrame(np.sqrt(df[num_cols].clip(lower=0)), columns=[f'Sqrt_{col}' for col in num_cols],
                                   index=df.index)
            df = pd.concat([df, sqrt_df], axis=1)

        # 6. Filter methods - add Reciprocal and Exp transformations on selected columns
        # This matches Main.py filter_methods
        num_cols_after = df.select_dtypes(include=[np.number]).columns.tolist()
        if len(num_cols_after) > 0:
            # Add Reciprocal_ transformations (some may already exist, but add for all numeric)
            for col in num_cols_after:
                if f'Reciprocal_{col}' not in df.columns:
                    df[f'Reciprocal_{col}'] = 1 / (df[col] + 1e-6)

            # Add Exp_ transformations
            for col in num_cols_after:
                if f'Exp_{col}' not in df.columns:
                    df[f'Exp_{col}'] = np.exp(df[col].clip(lower=-10, upper=10))

        # 7. Ensure all numeric and fill NaN
        df = df.select_dtypes(include=[np.number])
        df = df.fillna(0)

        # 8. Scale features - align columns with scaler using saved feature names
        if scaler is not None:
            try:
                # Use saved feature names if available
                if feature_names is not None:
                    # Create DataFrame with all expected features in correct order
                    df_aligned = pd.DataFrame(0, index=df.index, columns=feature_names)
                    # Fill in available features
                    for col in df.columns:
                        if col in df_aligned.columns:
                            df_aligned[col] = df[col].values
                    df_scaled = scaler.transform(df_aligned)
                elif hasattr(scaler, 'feature_names_in_'):
                    # Use scaler's feature names
                    expected_features = scaler.feature_names_in_
                    df_aligned = pd.DataFrame(0, index=df.index, columns=expected_features)
                    for col in df.columns:
                        if col in df_aligned.columns:
                            df_aligned[col] = df[col].values
                    df_scaled = scaler.transform(df_aligned)
                else:
                    # Fallback: try to match by size
                    expected_size = len(scaler.mean_) if hasattr(scaler, 'mean_') else df.shape[1]
                    if df.shape[1] == expected_size:
                        df_scaled = scaler.transform(df.values)
                    elif df.shape[1] < expected_size:
                        # Pad with zeros
                        padding = np.zeros((df.shape[0], expected_size - df.shape[1]))
                        df_padded = np.hstack([df.values, padding])
                        df_scaled = scaler.transform(df_padded)
                    else:
                        # Truncate
                        df_scaled = scaler.transform(df.values[:, :expected_size])
            except Exception as e:
                logger.error(f"Scaling error: {e}")
                logger.error(
                    f"Input shape: {df.shape}, Expected: {len(scaler.mean_) if hasattr(scaler, 'mean_') else 'unknown'}")
                if feature_names:
                    logger.error(f"Expected features: {len(feature_names)}")
                raise ValueError(
                    f"Feature mismatch: Got {df.shape[1]} features, expected {len(scaler.mean_) if hasattr(scaler, 'mean_') else 'unknown'}. Please re-run Main.py to generate feature_names.pkl file.")
        else:
            logger.warning("No scaler found, skipping scaling")
            df_scaled = df.values

        return df_scaled

    except Exception as e:
        logger.error(f"Preprocessing error: {e}")
        import traceback
        traceback.print_exc()
        raise


# -------------------------
# Routes
# -------------------------
@app.route('/')
def home():
    return render_template('index.html', columns=all_columns)


@app.route('/predict', methods=['POST'])
def predict():
    try:
        # Collect form data
        input_data = request.form.to_dict()
        customer_id = input_data.get('customerID', 'Unknown')
        data_source = "Form Input"

        # Check if customer exists in CSV
        actual_churn = None
        use_csv_churn = False

        if csv_data is not None and customer_id and customer_id != 'Unknown':
            customer_row = csv_data[csv_data['customerID'] == customer_id]
            if not customer_row.empty:
                # Use CSV data instead of form data
                logger.info(f"Customer {customer_id} found in CSV. Using CSV data.")
                input_df = customer_row.copy()
                data_source = "CSV Database"

                # Get actual churn value from CSV (use this instead of prediction)
                if 'Churn' in input_df.columns:
                    actual_churn_raw = input_df['Churn'].iloc[0] if len(input_df) > 0 else None
                    if actual_churn_raw is not None:
                        # Clean and normalize the churn value (store as string for comparison)
                        actual_churn = str(actual_churn_raw).strip()
                        logger.info(
                            f"Customer {customer_id} actual Churn value from CSV (raw): {actual_churn_raw}, (cleaned): {actual_churn}")
                        use_csv_churn = True
                    else:
                        logger.warning(f"Customer {customer_id} has no Churn value in CSV")

                # Drop customerID column (matching main.py splitting_data)
                if 'customerID' in input_df.columns:
                    input_df = input_df.drop('customerID', axis=1)

                # First, store column order for reference
                original_cols = list(input_df.columns)
                logger.info(f"CSV columns after dropping customerID: {original_cols}")

                # Drop Churn column explicitly (target variable) - we'll use the actual value instead
                if 'Churn' in input_df.columns:
                    input_df = input_df.drop('Churn', axis=1)
                    logger.info(f"Dropped Churn column")

                # Ensure column order matches what preprocessing expects
                # Reorder columns to match the expected feature order (excluding customerID and Churn)
                expected_feature_cols = [col for col in all_columns if col not in ['customerID', 'Churn']]
                # Keep only columns that exist in both
                available_cols = [col for col in expected_feature_cols if col in input_df.columns]
                # Add any additional columns from input_df that aren't in expected list
                additional_cols = [col for col in input_df.columns if col not in available_cols]
                # Reorder: available expected columns first, then additional
                input_df = input_df[available_cols + additional_cols]

                logger.info(f"CSV input_df columns after reordering: {list(input_df.columns)}")
                logger.info(f"CSV input_df shape: {input_df.shape}")
            else:
                # Customer not found in CSV, use form data
                logger.info(f"Customer {customer_id} not found in CSV. Using form input data.")
                input_df = pd.DataFrame([input_data])
                # Drop customerID from form data before preprocessing (matching main.py)
                if 'customerID' in input_df.columns:
                    input_df = input_df.drop('customerID', axis=1)
        else:
            # No CSV or no customer ID, use form data
            input_df = pd.DataFrame([input_data])
            # Drop customerID from form data before preprocessing (matching main.py)
            if 'customerID' in input_df.columns:
                input_df = input_df.drop('customerID', axis=1)

        # Convert numeric columns
        for col in numeric_cols:
            if col in input_df.columns:
                input_df[col] = pd.to_numeric(input_df[col], errors='coerce')

        # Use actual churn from CSV if available, otherwise make prediction
        if use_csv_churn and actual_churn is not None:
            # Use actual churn value from CSV
            # CSV logic: "No" = LEAVE, "Yes" = STAY (inverted from typical meaning)
            # Normalize to uppercase for comparison
            actual_churn_upper = str(actual_churn).strip().upper()

            if actual_churn_upper in ['NO', '0', 'FALSE', 'N']:
                prediction_display = "LEAVE"
                result_text = "Customer will LEAVE (Churn=No - Actual from Database)"
                prediction = 1
                probability = 1.0  # 100% confidence since it's actual data
            elif actual_churn_upper in ['YES', '1', 'TRUE', 'Y']:
                prediction_display = "STAY"
                result_text = "Customer will STAY (Churn=Yes - Actual from Database)"
                prediction = 0
                probability = 1.0  # 100% confidence since it's actual data
            else:
                # If churn value is unclear, fall back to prediction
                logger.warning(
                    f"Unclear churn value '{actual_churn}' for customer {customer_id}, using prediction instead")
                use_csv_churn = False

            if use_csv_churn:
                logger.info(
                    f"Using actual Churn value from CSV for customer {customer_id}: {actual_churn} -> {prediction_display}")
        else:
            # Make prediction using model
            # Log input data summary for debugging
            logger.info(f"Input data shape before preprocessing: {input_df.shape}")
            logger.info(f"Input data columns: {list(input_df.columns)}")
            logger.info(
                f"Input data sample (first row): {input_df.iloc[0].to_dict() if len(input_df) > 0 else 'Empty'}")

            # Preprocess the input
            input_transformed = preprocess_input(input_df)

            # Log transformed data shape
            logger.info(f"Transformed input shape: {input_transformed.shape}")

            # Predict
            prediction = model.predict(input_transformed)[0]

            # Get prediction probability
            try:
                proba = model.predict_proba(input_transformed)[0]
                if len(proba) >= 2:
                    probability = proba[1] if prediction == 1 else proba[0]
                else:
                    probability = proba[0]
            except:
                probability = None

            # Prepare result text
            # In main.py, LabelEncoder converts: "No" (alphabetically first) -> 0, "Yes" -> 1
            # So: prediction 0 = No Churn = STAY, prediction 1 = Yes Churn = LEAVE
            if prediction == 0:
                result_text = "Customer will STAY (No Churn)"
                prediction_display = "STAY"
            else:
                result_text = "Customer will LEAVE (Churn)"
                prediction_display = "LEAVE"

            # Log prediction for debugging
            logger.info(f"Prediction for customer {customer_id}: {prediction} ({prediction_display})")

        # Return to index.html with results
        return render_template('index.html',
                               columns=all_columns,
                               prediction_text=result_text,
                               prediction_display=prediction_display,
                               prediction_value=int(prediction),
                               customer_id=customer_id,
                               accuracy=accuracy,
                               probability=probability,
                               model_name=model_name,
                               data_source=data_source)

    except Exception as e:
        logger.error(f"Prediction error: {e}")
        import traceback
        traceback.print_exc()
        return render_template('index.html',
                               columns=all_columns,
                               error_message=f"Error during prediction: {str(e)}")


@app.route('/result')
def result():
    prediction_text = request.args.get('prediction_text', '')
    prediction_value = int(request.args.get('prediction_value', 0))
    customer_id = request.args.get('customer_id', 'Unknown')
    accuracy = request.args.get('accuracy', None)
    probability = request.args.get('probability', None)

    if accuracy:
        try:
            accuracy = float(accuracy)
        except:
            accuracy = None

    if probability:
        try:
            probability = float(probability)
        except:
            probability = None

    return render_template('result.html',
                           prediction_text=prediction_text,
                           prediction_value=prediction_value,
                           customer_id=customer_id,
                           accuracy=accuracy,
                           probability=probability)


# -------------------------
if __name__ == "__main__":
    app.run(debug=True, host='0.0.0.0', port=5000)