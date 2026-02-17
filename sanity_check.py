import pandas as pd
import numpy as np
import joblib
import json
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.metrics import roc_auc_score, confusion_matrix, classification_report
from train_model_advanced import AdvancedPreDelinquencyModel

def run_sanity_checks():
    # 1. Setup and Data Loading
    print("--- Loading Model and Data ---")
    pipeline = AdvancedPreDelinquencyModel('banking_temporal_data.csv')
    pipeline.load_data()
    pipeline.engineer_temporal_features()
    pipeline.prepare_time_based_split(train_months=9)
    
    # Load trained model
    model = joblib.load('models/delinquency_model_advanced.pkl')
    pipeline.model = model
    
    # Get predictions
    y_prob = model.predict_proba(pipeline.X_test)[:, 1]
    y_pred = model.predict(pipeline.X_test)
    
    # 2. Check 1: Shuffle Target Test
    print("\n--- [1] Shuffle Target Test ---")
    y_test_shuffled = pipeline.y_test.copy().values
    np.random.shuffle(y_test_shuffled)
    shuffle_auc = roc_auc_score(y_test_shuffled, y_prob)
    print(f"Shuffled Target ROC-AUC: {shuffle_auc:.4f}")
    print("Note: Should be near 0.5")
    
    # 3. Check 2: Confusion Matrix
    print("\n--- [2] Confusion Matrix ---")
    cm = confusion_matrix(pipeline.y_test, y_pred)
    print("Confusion Matrix:")
    print(cm)
    
    # 4. Check 3: Top 5 Features Distribution Overlap
    print("\n--- [3] Plotting Distribution Overlap (Top 5) ---")
    with open('models/model_metadata_advanced.json', 'r') as f:
        metadata = json.load(f)
    
    top_features = [f['feature'] for f in metadata['feature_importance_top5']]
    print(f"Top 5 Features: {top_features}")
    
    # Create plots directory if not exists
    import os
    os.makedirs('plots/sanity_checks', exist_ok=True)
    
    plt.figure(figsize=(15, 10))
    for i, feature in enumerate(top_features):
        plt.subplot(2, 3, i+1)
        sns.kdeplot(data=pipeline.X_test[pipeline.y_test == 0][feature], label='No Default', fill=True, alpha=0.5)
        sns.kdeplot(data=pipeline.X_test[pipeline.y_test == 1][feature], label='Default', fill=True, alpha=0.5)
        plt.title(f'Overlap: {feature}')
        plt.legend()
    
    plt.tight_layout()
    plt.savefig('plots/sanity_checks/feature_overlap.png')
    print("Saved distribution overlap plot to plots/sanity_checks/feature_overlap.png")
    
    # Reporting
    pos_count = int(pipeline.y_test.sum())
    total_count = len(pipeline.y_test)
    print(f"\nTest set positive count: {pos_count} (out of {total_count})")
    
    # Top 5 importance
    print("\nTop 5 Feature Importances:")
    for f in metadata['feature_importance_top5']:
        print(f" - {f['feature']}: {f['importance']:.4f}")

if __name__ == "__main__":
    run_sanity_checks()
