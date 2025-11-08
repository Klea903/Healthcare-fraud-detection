from flask import Flask, request, jsonify
from flask_cors import CORS
import pandas as pd
import numpy as np
from sklearn.ensemble import IsolationForest, RandomForestClassifier
from sklearn.preprocessing import LabelEncoder
import os
import warnings
warnings.filterwarnings('ignore')

app = Flask(__name__)
CORS(app)

# Global variables to store model and data
model = None
label_encoders = {}
feature_cols = []
df_original = None

@app.route('/health', methods=['GET'])
def health_check():
    return jsonify({'status': 'healthy', 'message': 'Backend is running'}), 200

@app.route('/upload', methods=['POST'])
def upload_file():
    """Upload and process CSV file"""
    global df_original
    
    try:
        if 'file' not in request.files:
            return jsonify({'error': 'No file provided'}), 400
        
        file = request.files['file']
        
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
        
        if not file.filename.endswith('.csv'):
            return jsonify({'error': 'File must be a CSV'}), 400
        
        # Read the CSV
        df = pd.read_csv(file)
        df_original = df.copy()
        
        return jsonify({
            'message': 'File uploaded successfully',
            'records': len(df),
            'columns': len(df.columns),
            'column_names': df.columns.tolist()
        }), 200
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/train', methods=['POST'])
def train_model():
    """Train the fraud detection model"""
    global model, label_encoders, feature_cols, df_original
    
    try:
        if df_original is None:
            return jsonify({'error': 'Please upload data first'}), 400
        
        df = df_original.copy()
        
        # Convert numeric columns
        numeric_columns = [
            'Number of Services',
            'Number of Medicare Beneficiaries',
            'Number of Distinct Medicare Beneficiary/Per Day Services',
            'Average Medicare Allowed Amount',
            'Average Submitted Charge Amount',
            'Average Medicare Payment Amount',
            'Average Medicare Standardized Amount'
        ]
        
        for col in numeric_columns:
            if col in df.columns:
                df[col] = pd.to_numeric(df[col], errors='coerce')
        
        df = df.fillna(0)
        
        # Create fraud indicators
        df['Charge_vs_Payment_Ratio'] = df['Average Submitted Charge Amount'] / (df['Average Medicare Payment Amount'] + 1)
        df['Beneficiaries_per_Service'] = df['Number of Medicare Beneficiaries'] / (df['Number of Services'] + 1)
        df['Services_per_Day'] = df['Number of Services'] / (df['Number of Distinct Medicare Beneficiary/Per Day Services'] + 1)
        df['Payment_vs_Allowed_Ratio'] = df['Average Medicare Payment Amount'] / (df['Average Medicare Allowed Amount'] + 1)
        
        # Encode categorical variables
        label_encoders = {}
        categorical_cols = ['Medicare Participation Indicator', 'Place of Service', 'HCPCS Drug Indicator']
        
        for col in categorical_cols:
            if col in df.columns:
                le = LabelEncoder()
                df[col + '_encoded'] = le.fit_transform(df[col].astype(str))
                label_encoders[col] = le
        
        # Select features
        feature_cols = [
            'Number of Services',
            'Number of Medicare Beneficiaries',
            'Number of Distinct Medicare Beneficiary/Per Day Services',
            'Average Medicare Allowed Amount',
            'Average Submitted Charge Amount',
            'Average Medicare Payment Amount',
            'Average Medicare Standardized Amount',
            'Charge_vs_Payment_Ratio',
            'Beneficiaries_per_Service',
            'Services_per_Day',
            'Payment_vs_Allowed_Ratio',
            'Medicare Participation Indicator_encoded',
            'Place of Service_encoded',
            'HCPCS Drug Indicator_encoded'
        ]
        
        X = df[feature_cols].copy()
        
        # Convert to numeric and clean
        for col in X.columns:
            X[col] = pd.to_numeric(X[col], errors='coerce')
        
        X = X.fillna(0)
        X = X.replace([np.inf, -np.inf], 0)
        
        # Train Isolation Forest
        model = IsolationForest(
            contamination=0.1,
            random_state=42,
            n_estimators=100
        )
        
        predictions = model.fit_predict(X)
        fraud_count = (predictions == -1).sum()
        normal_count = (predictions == 1).sum()
        
        return jsonify({
            'message': 'Model trained successfully',
            'total_records': len(df),
            'fraudulent_detected': int(fraud_count),
            'normal_detected': int(normal_count),
            'fraud_percentage': float((fraud_count / len(df)) * 100)
        }), 200
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/predict', methods=['POST'])
def predict():
    """Predict fraud for new data"""
    global model, label_encoders, feature_cols
    
    try:
        if model is None:
            return jsonify({'error': 'Please train the model first'}), 400
        
        data = request.json
        
        if not data:
            return jsonify({'error': 'No data provided'}), 400
        
        # Create a DataFrame from input
        df = pd.DataFrame([data])
        
        # Convert numeric columns
        numeric_columns = [
            'Number of Services',
            'Number of Medicare Beneficiaries',
            'Number of Distinct Medicare Beneficiary/Per Day Services',
            'Average Medicare Allowed Amount',
            'Average Submitted Charge Amount',
            'Average Medicare Payment Amount',
            'Average Medicare Standardized Amount'
        ]
        
        for col in numeric_columns:
            if col in df.columns:
                df[col] = pd.to_numeric(df[col], errors='coerce')
        
        df = df.fillna(0)
        
        # Create derived features
        df['Charge_vs_Payment_Ratio'] = df['Average Submitted Charge Amount'] / (df['Average Medicare Payment Amount'] + 1)
        df['Beneficiaries_per_Service'] = df['Number of Medicare Beneficiaries'] / (df['Number of Services'] + 1)
        df['Services_per_Day'] = df['Number of Services'] / (df['Number of Distinct Medicare Beneficiary/Per Day Services'] + 1)
        df['Payment_vs_Allowed_Ratio'] = df['Average Medicare Payment Amount'] / (df['Average Medicare Allowed Amount'] + 1)
        
        # Encode categorical variables
        for col, le in label_encoders.items():
            if col in df.columns:
                try:
                    df[col + '_encoded'] = le.transform(df[col].astype(str))
                except:
                    df[col + '_encoded'] = 0
        
        # Prepare features
        X = df[feature_cols].copy()
        
        for col in X.columns:
            X[col] = pd.to_numeric(X[col], errors='coerce')
        
        X = X.fillna(0)
        X = X.replace([np.inf, -np.inf], 0)
        
        # Make prediction
        prediction = model.predict(X)[0]
        anomaly_score = model.score_samples(X)[0]
        
        is_fraud = prediction == -1
        
        return jsonify({
            'is_fraud': bool(is_fraud),
            'anomaly_score': float(anomaly_score),
            'risk_level': 'High Risk' if is_fraud else 'Low Risk',
            'confidence': abs(float(anomaly_score))
        }), 200
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/statistics', methods=['GET'])
def get_statistics():
    """Get statistics about the loaded data"""
    global df_original, model
    
    try:
        if df_original is None:
            return jsonify({'error': 'No data loaded'}), 400
        
        stats = {
            'total_records': len(df_original),
            'total_columns': len(df_original.columns),
            'model_trained': model is not None
        }
        
        if model is not None:
            # Get predictions for all data
            df = df_original.copy()
            
            # Process data (same as training)
            numeric_columns = [
                'Number of Services',
                'Number of Medicare Beneficiaries',
                'Number of Distinct Medicare Beneficiary/Per Day Services',
                'Average Medicare Allowed Amount',
                'Average Submitted Charge Amount',
                'Average Medicare Payment Amount',
                'Average Medicare Standardized Amount'
            ]
            
            for col in numeric_columns:
                if col in df.columns:
                    df[col] = pd.to_numeric(df[col], errors='coerce')
            
            df = df.fillna(0)
            
            df['Charge_vs_Payment_Ratio'] = df['Average Submitted Charge Amount'] / (df['Average Medicare Payment Amount'] + 1)
            df['Beneficiaries_per_Service'] = df['Number of Medicare Beneficiaries'] / (df['Number of Services'] + 1)
            df['Services_per_Day'] = df['Number of Services'] / (df['Number of Distinct Medicare Beneficiary/Per Day Services'] + 1)
            df['Payment_vs_Allowed_Ratio'] = df['Average Medicare Payment Amount'] / (df['Average Medicare Allowed Amount'] + 1)
            
            for col, le in label_encoders.items():
                if col in df.columns:
                    df[col + '_encoded'] = le.transform(df[col].astype(str))
            
            X = df[feature_cols].copy()
            
            for col in X.columns:
                X[col] = pd.to_numeric(X[col], errors='coerce')
            
            X = X.fillna(0)
            X = X.replace([np.inf, -np.inf], 0)
            
            predictions = model.predict(X)
            fraud_count = (predictions == -1).sum()
            
            stats['fraudulent_count'] = int(fraud_count)
            stats['normal_count'] = int((predictions == 1).sum())
            stats['fraud_percentage'] = float((fraud_count / len(df)) * 100)
        
        return jsonify(stats), 200
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
