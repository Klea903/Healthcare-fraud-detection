import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.ensemble import IsolationForest, RandomForestClassifier
from sklearn.metrics import classification_report, confusion_matrix
import warnings
warnings.filterwarnings('ignore')

print("="*60)
print("HEALTHCARE PROVIDER FRAUD DETECTION")
print("="*60)

print("\nLoading data...")
df = pd.read_csv('Healthcare Providers.csv')

print(f"✓ Loaded {len(df)} records")
print(f"Columns: {len(df.columns)}")

print("\nData Overview:")
print(df.head())

print("\n" + "="*60)
print("DATA PREPROCESSING")
print("="*60)

# Convert numeric columns that are stored as strings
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
    df[col] = pd.to_numeric(df[col], errors='coerce')

# Fill missing values
df = df.fillna(0)

print(f"✓ Converted {len(numeric_columns)} columns to numeric")

# Create fraud indicators based on suspicious patterns
print("\nCreating fraud indicator features...")

# Calculate suspicious metrics
df['Charge_vs_Payment_Ratio'] = df['Average Submitted Charge Amount'] / (df['Average Medicare Payment Amount'] + 1)
df['Beneficiaries_per_Service'] = df['Number of Medicare Beneficiaries'] / (df['Number of Services'] + 1)
df['Services_per_Day'] = df['Number of Services'] / (df['Number of Distinct Medicare Beneficiary/Per Day Services'] + 1)
df['Payment_vs_Allowed_Ratio'] = df['Average Medicare Payment Amount'] / (df['Average Medicare Allowed Amount'] + 1)

# Encode categorical variables
label_encoders = {}
categorical_cols = ['Medicare Participation Indicator', 'Place of Service', 'HCPCS Drug Indicator']

for col in categorical_cols:
    le = LabelEncoder()
    df[col + '_encoded'] = le.fit_transform(df[col].astype(str))
    label_encoders[col] = le

print(f"✓ Created derived features for fraud detection")

# Work with individual records instead of aggregating
print("\nPreparing features for analysis...")

# Select numeric features for fraud detection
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

# Convert all to numeric
for col in X.columns:
    X[col] = pd.to_numeric(X[col], errors='coerce')

# Fill missing and infinite values
X = X.fillna(0)
X = X.replace([np.inf, -np.inf], 0)

print(f"✓ Prepared {len(X)} records with {len(feature_cols)} features")

print(f"\nFeature matrix shape: {X.shape}")

print("\n" + "="*60)
print("ANOMALY DETECTION (Unsupervised)")
print("="*60)

# Use Isolation Forest for anomaly detection (no labels needed)
print("\nTraining Isolation Forest model...")
iso_forest = IsolationForest(
    contamination=0.1,  # Assume 10% are anomalies/fraud
    random_state=42,
    n_estimators=100
)

# Predict anomalies (-1 = anomaly/fraud, 1 = normal)
predictions = iso_forest.fit_predict(X)
anomaly_scores = iso_forest.score_samples(X)

# Convert to binary (1 = fraud, 0 = normal)
fraud_predictions = (predictions == -1).astype(int)

# Create provider_features DataFrame with original info - MOVED BEFORE ASSIGNMENTS
provider_features = df.copy()

# Assign predictions and scores
provider_features['Fraud_Prediction'] = fraud_predictions
provider_features['Anomaly_Score'] = anomaly_scores

print(f"\n✓ Model trained successfully")
print(f"\nFraud Detection Results:")
print(f"Total providers analyzed: {len(provider_features)}")
print(f"Flagged as fraudulent: {fraud_predictions.sum()} ({(fraud_predictions.sum()/len(fraud_predictions))*100:.2f}%)")
print(f"Classified as normal: {(fraud_predictions == 0).sum()} ({((fraud_predictions == 0).sum()/len(fraud_predictions))*100:.2f}%)")

print("\n" + "="*60)
print("TOP SUSPICIOUS PROVIDERS")
print("="*60)

# Show most suspicious cases
suspicious = provider_features[provider_features['Fraud_Prediction'] == 1].sort_values('Anomaly_Score')
print(f"\nTop 10 most suspicious providers:")
print(suspicious.head(10)[['Medicare Participation Indicator', 'Place of Service', 
                            'Number of Services', 'Average Submitted Charge Amount', 
                            'Anomaly_Score']])

print("\n" + "="*60)
print("FEATURE IMPORTANCE ANALYSIS")
print("="*60)

# Train a Random Forest to understand which features indicate fraud
rf = RandomForestClassifier(n_estimators=100, random_state=42)
rf.fit(X, fraud_predictions)

# Get feature importance
feature_importance = pd.DataFrame({
    'Feature': feature_cols,
    'Importance': rf.feature_importances_
}).sort_values('Importance', ascending=False)

print("\nTop 10 most important features for fraud detection:")
print(feature_importance.head(10))

print("\n" + "="*60)
print("SAVING RESULTS")
print("="*60)

# Save results
provider_features.to_csv('fraud_detection_results.csv', index=False)
print("✓ Results saved to 'fraud_detection_results.csv'")

# Save suspicious providers only
suspicious.to_csv('suspicious_providers.csv', index=False)
print(f"✓ Suspicious providers saved to 'suspicious_providers.csv'")

print("\n" + "="*60)
print("✓ ANALYSIS COMPLETE!")
print("="*60)

print("\nNext steps:")
print("1. Review 'fraud_detection_results.csv' for all providers")
print("2. Investigate providers in 'suspicious_providers.csv'")
print("3. Focus on those with lowest anomaly scores (most anomalous)")