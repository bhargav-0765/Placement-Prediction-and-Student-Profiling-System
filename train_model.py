import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import joblib
import os
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.cluster import KMeans
from sklearn.metrics import accuracy_score, confusion_matrix, classification_report

# ==========================================
# FULL END-TO-END DATA SCIENCE PIPELINE
# ==========================================

print("=== STEP 1: LOAD DATASET ===")
df = pd.read_csv('kaggle_placement_data.csv')
print(f"Dataset Loaded Successfully! Shape: {df.shape}")

print("\n=== STEP 2: UNDERSTAND DATASET ===")
print("First 5 rows:")
print(df.head())
print("\nDataset Info:")
print(df.info())

print("\n=== STEP 3: DATA CLEANING ===")
# Handle missing data & duplicates
df = df.dropna()
df = df.drop_duplicates()
print(f"Dataset after cleaning (nulls/duplicates removed). New shape: {df.shape}")

print("\n=== STEP 4: EXPLORATORY DATA ANALYSIS (EDA) ===")
# Ensure visuals folder exists
os.makedirs('static/analytics', exist_ok=True)

# Select numerical features for EDA
num_cols = ['CGPA', 'Internships', 'Projects', 'Certifications', 'Aptitude_Test_Score', 'Coding_Skills']
df['Placement_Status_Encoded'] = df['Placement_Status'].apply(lambda x: 1 if x == 'Placed' else 0)

# Correlation Matrix
plt.figure(figsize=(10, 8))
corr_matrix = df[num_cols + ['Placement_Status_Encoded']].corr()
sns.heatmap(corr_matrix, annot=True, cmap='coolwarm', fmt=".2f")
plt.title("Feature Correlation Matrix")
plt.savefig('static/analytics/correlation_heatmap.png')
plt.close()

# Histograms
df[num_cols].hist(figsize=(12, 10), bins=20, color='skyblue', edgecolor='black')
plt.suptitle("Feature Distributions")
plt.savefig('static/analytics/feature_histograms.png')
plt.close()
print("EDA Complete! Saved correlation_heatmap.png and feature_histograms.png.")

print("\n=== STEP 5: FEATURE & TARGET SELECTION ===")
X = df[num_cols]
y = df['Placement_Status_Encoded']
print(f"Features: {num_cols}")
print(f"Target: Placement_Status_Encoded")

print("\n=== STEP 6: TRAIN-TEST SPLIT ===")
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
print(f"Training Size: {len(X_train)} (80%)")
print(f"Testing Size: {len(X_test)} (20%)")

print("\n=== STEP 7: CREATE & TRAIN MODEL ===")
rf_model = RandomForestClassifier(n_estimators=100, random_state=42)
rf_model.fit(X_train, y_train)
print("RandomForestClassifier trained successfully.")

kmeans_model = KMeans(n_clusters=4, random_state=42, n_init=10)
kmeans_model.fit(X_train)
print("K-Means Clustering trained successfully.")

print("\n=== STEP 8: EVALUATE MODEL ===")
y_pred = rf_model.predict(X_test)

acc = accuracy_score(y_test, y_pred)
print(f"Accuracy Score: {acc * 100:.2f}%\n")

print("Confusion Matrix:")
print(confusion_matrix(y_test, y_pred))

print("\nClassification Report:")
print(classification_report(y_test, y_pred))

print("\n=== STEP 9: DATA ANALYTICS ON RESULTS ===")
# Feature Importance
importances = rf_model.feature_importances_
feature_imp_df = pd.DataFrame({'Feature': num_cols, 'Importance': importances})
feature_imp_df = feature_imp_df.sort_values(by='Importance', ascending=False)

plt.figure(figsize=(10, 6))
sns.barplot(x='Importance', y='Feature', data=feature_imp_df, palette='viridis')
plt.title("Random Forest Feature Importance")
plt.savefig('static/analytics/feature_importance.png')
plt.close()

print("Feature Importance:")
print(feature_imp_df)
print("Saved feature_importance.png.")

print("\n=== STEP 10: SAVE TRAINED MODEL ===")
os.makedirs('predictor/ml_model', exist_ok=True)
joblib.dump(rf_model, 'predictor/ml_model/placement_model.joblib')
joblib.dump(kmeans_model, 'predictor/ml_model/cluster_model.joblib')

print("Models saved successfully to predictor/ml_model/")
print("PIPELINE EXECUTION COMPLETE!")
