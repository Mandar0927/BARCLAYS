import pandas as pd
import numpy as np
import joblib
import xgboost as xgb
from sklearn.model_selection import train_test_split, RandomizedSearchCV
from sklearn.metrics import recall_score, precision_score, classification_report
from imblearn.over_sampling import SMOTE

def optimize():
    print("Loading data for optimization...")
    df = pd.read_csv('delinquency_signals.csv')
    X = df.drop(columns=['cust_id', 'will_default_4w'])
    y = df['will_default_4w']
    
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)
    
    # Apply SMOTE to handle imbalance
    smote = SMOTE(random_state=42)
    X_resampled, y_resampled = smote.fit_resample(X_train, y_train)
    
    # Define Parameter Grid
    param_grid = {
        'n_estimators': [100, 200, 300],
        'max_depth': [3, 4, 5, 6],
        'learning_rate': [0.01, 0.05, 0.1, 0.2],
        'subsample': [0.7, 0.8, 0.9],
        'colsample_bytree': [0.7, 0.8, 0.9],
        'gamma': [0, 0.1, 0.2]
    }
    
    # Use scale_pos_weight to favor recall
    clf = xgb.XGBClassifier(
        scale_pos_weight=3,
        use_label_encoder=False,
        eval_metric='logloss',
        random_state=42
    )
    
    print("Running RandomizedSearchCV (scoring='recall')...")
    search = RandomizedSearchCV(
        clf, 
        param_distributions=param_grid, 
        n_iter=10, 
        scoring='recall', 
        cv=3, 
        verbose=1, 
        random_state=42,
        n_jobs=-1
    )
    
    search.fit(X_resampled, y_resampled)
    
    best_model = search.best_estimator_
    print(f"Best Parameters: {search.best_params_}")
    
    # Evaluate
    y_pred = best_model.predict(X_test)
    recall = recall_score(y_test, y_pred)
    precision = precision_score(y_test, y_pred)
    
    print(f"Recall: {recall:.4f}")
    print(f"Precision: {precision:.4f}")
    print("\nFinal Classification Report:")
    print(classification_report(y_test, y_pred))
    
    # Save optimized model
    joblib.dump(best_model, 'models/delinquency_engine_final.pkl')
    # Use list() to ensure it's a serializable list
    joblib.dump(list(X.columns), 'models/feature_names_final.pkl')
    
    print("Optimized model saved as models/delinquency_engine_final.pkl")
    print(f"Features saved: {list(X.columns)}")

if __name__ == "__main__":
    optimize()
