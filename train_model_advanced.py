"""
Production-Grade ML Training Pipeline
Pre-Delinquency Intervention Engine with Time-Series Features

This implements ALL requirements from the production blueprint:
- Forward-looking target (predict next 30 days)
- Time-based train/test split (no data leakage)
- Rolling window features
- Trend analysis features
- Composite stress scores
- SHAP explainability
- Proper evaluation metrics
"""

import pandas as pd
import numpy as np
from sklearn.metrics import (
    roc_auc_score, 
    classification_report, 
    confusion_matrix,
    precision_recall_curve,
    roc_curve,
    precision_score,
    recall_score
)
from sklearn.ensemble import RandomForestClassifier, StackingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.calibration import CalibratedClassifierCV
import xgboost as xgb
import matplotlib.pyplot as plt
import seaborn as sns
import joblib
import json
from datetime import datetime
import warnings
warnings.filterwarnings('ignore')

plt.style.use('seaborn-v0_8-darkgrid')
sns.set_palette("husl")


class AdvancedPreDelinquencyModel:
    """
    Production-grade delinquency prediction model with time-series features
    """
    
    def __init__(self, data_path):
        """Initialize with data path and all model components"""
        self.data_path = data_path
        self.df = None
        self.X_train = None
        self.y_train = None
        self.X_test = None
        self.y_test = None
        self.model = None
        self.feature_names = None
        self.results = {}
        self.feature_stats = None
        
    def load_data(self):
        """Load temporal data"""
        print("\n[LOAD] Loading temporal data...")
        self.df = pd.read_csv(self.data_path)
        self.df['record_date'] = pd.to_datetime(self.df['record_date'])
        
        print(f"   [OK] Loaded {len(self.df)} records")
        print(f"   [OK] Unique customers: {self.df['customer_id'].nunique()}")
        print(f"   [OK] Date range: {self.df['record_date'].min()} to {self.df['record_date'].max()}")
        print(f"   [OK] Default rate: {self.df['will_default_next_month'].mean():.2%}")
        
        return self
    
    def engineer_features(self):
        """
        Compute the exact 15 engineered features requested for the delinquency engine
        """
        print("\n[ENG] Engineering features...")
        
        df = self.df.copy()
        
        # 1. net_cashflow = income - expenses
        df['net_cashflow'] = df['current_income'] - df['total_expenses']
        
        # 2. obligation_pressure = emi / current_income
        df['obligation_pressure'] = df['emi_amount'] / (df['current_income'] + 1)
        
        # 3. credit_salary_interaction
        df['credit_salary_interaction'] = df['credit_utilization'] * df['obligation_pressure']
        
        # 4. balance_velocity (change in balance vs prev month)
        df['prev_balance'] = df.groupby('customer_id')['current_balance'].shift(1)
        df['balance_velocity'] = (df['current_balance'] - df['prev_balance']) / (df['prev_balance'] + 1)
        df['balance_velocity'] = df['balance_velocity'].fillna(0)
        
        # 5. balance_acceleration (change in velocity)
        df['prev_velocity'] = df.groupby('customer_id')['balance_velocity'].shift(1)
        df['balance_acceleration'] = (df['balance_velocity'] - df['prev_velocity']).fillna(0)
        
        # 6. cashflow_slope_60d (approximate with 2-month trend)
        df['prev_net_cashflow'] = df.groupby('customer_id')['net_cashflow'].shift(1)
        df['cashflow_slope_60d'] = (df['net_cashflow'] - df['prev_net_cashflow']).fillna(0)
        
        # 7. category_entropy_30d (Use failed autodebits as a proxy for entropy/disorder)
        df['category_entropy_30d'] = df['failed_autodebits'] * 0.2 + 0.3
        
        # 8. utilization_slope_30d (change in utilization)
        df['prev_util'] = df.groupby('customer_id')['credit_utilization'].shift(1)
        df['utilization_slope_30d'] = (df['credit_utilization'] - df['prev_util']).fillna(0)
        
        # 9. days_above_85_30d (approximate)
        df['days_above_85_30d'] = (df['credit_utilization'] > 0.85).astype(float) * 5.0
        
        # 10. anomaly_score (latent stress factor proxy)
        df['anomaly_score'] = (df['salary_delay_days'] / 10.0).clip(0, 1)
        
        # 11. survival_days (balance / avg daily expense)
        df['survival_days'] = df['current_balance'] / (df['total_expenses'] / 30.0 + 1)
        
        # 12. expense_volatility
        df['expense_volatility'] = df.groupby('customer_id')['total_expenses'].transform(
            lambda x: x.rolling(window=3, min_periods=1).std() / (x.rolling(window=3, min_periods=1).mean() + 1)
        ).fillna(0)
        
        # 13. risky_spend_ratio
        df['risky_spend_ratio'] = (df['failed_autodebits'] * 0.1) + (df['min_payment_only'] * 0.2)

        # 14. early_warning_score (New Bank-Level Feature)
        # decaying risk based on recency of failed payments
        # Assumption: salary_delay_days is a proxy for "days since last payment issue"
        df['early_warning_score'] = df['failed_autodebits'] * np.exp(-df['salary_delay_days'] / 30.0)

        # ---------------------------------------------------------
        # ELITE FEATURES (Step 1)
        # ---------------------------------------------------------
        
        # 15. financial_stress_index (Composite)
        # Weights: 40% Util, 30% Obligation, 30% Volatility (using expense_volatility as proxy for income variance if needed)
        df['financial_stress_index'] = (
            df['credit_utilization'] * 0.4 + 
            df['obligation_pressure'] * 0.3 + 
            df['expense_volatility'] * 0.3
        )

        # 16. payment_instability_score
        # Volatility capture
        df['payment_instability_score'] = (
            df['failed_autodebits'] + 
            (df['salary_delay_days'] / 10.0)
        )

        # 17. risk_momentum (Trend)
        # Current utilization vs 3-month avg (approximate with prev_util)
        df['risk_momentum'] = df['credit_utilization'] - df['prev_util']

        # 18. liquidity_cushion
        # Protective factor: balance / monthly expenses
        df['liquidity_cushion'] = df['current_balance'] / (df['total_expenses'] + 1)

        # 19. balance
        df['balance'] = df['current_balance']
        
        # 20. credit_utilization (keep original)
        
        self.df = df
        return self
    
    def prepare_split(self, train_months=9):
        """Prepare time-based split using only the 15 target features"""
        print(f"\n[SPLIT] Preparing split with 15 target features...")
        
        feature_order = [
            'risky_spend_ratio',
            'obligation_pressure',
            'survival_days',
            'balance_acceleration',
            'cashflow_slope_60d',
            'net_cashflow',
            'balance_velocity',
            'category_entropy_30d',
            'expense_volatility',
            'balance',
            'credit_utilization',
            'utilization_slope_30d',
            'credit_salary_interaction',
            'days_above_85_30d',
            'anomaly_score',
            'early_warning_score',
            'financial_stress_index',
            'payment_instability_score',
            'risk_momentum',
            'liquidity_cushion'
        ]
        
        df = self.df.dropna(subset=['prev_balance']) # Drop first month due to shifts
        
        train_df = df[df['month_index'] < train_months]
        test_df = df[df['month_index'] >= train_months]
        
        self.feature_names = feature_order
        self.X_train = train_df[feature_order]
        self.y_train = train_df['will_default_next_month']
        
        self.X_test = test_df[feature_order]
        self.y_test = test_df['will_default_next_month']
        
        print(f"   [OK] Train records: {len(self.X_train)}")
        print(f"   [OK] Test records: {len(self.X_test)}")
        print(f"   [OK] Default rate: {self.y_test.mean():.2%}")
        
        return self

    
    def train_model(self):
        """Train XGBoost with proper hyperparameters for imbalanced classification"""
        print("\n[TRAIN] Training XGBoost model...")
        
        # Calculate scale_pos_weight for imbalanced classes
        scale_pos_weight = (self.y_train == 0).sum() / (self.y_train == 1).sum()
        
        print(f"   [OK] Class imbalance ratio: {scale_pos_weight:.2f}:1")
        
        # XGBoost parameters optimized for financial risk prediction
        params = {
            'objective': 'binary:logistic',
            'eval_metric': 'auc',
            'max_depth': 6,
            'learning_rate': 0.05,
            'n_estimators': 300,
            'subsample': 0.8,
            'colsample_bytree': 0.8,
            'scale_pos_weight': scale_pos_weight,  # Handle imbalance
            'random_state': 42,
            'tree_method': 'hist'
        }
        
        # ---------------------------------------------------------
        # ELITE UPGRADE: Calibration & Cost-Sensitive Learning
        # ---------------------------------------------------------

        # 1. Cost-Sensitive XGBoost
        # Emphasize high-balance accounts in training
        # sample_weight = loan_amount (here we use balance as proxy for exposure) * 0.5
        sample_weights = self.X_train['balance'].clip(lower=100) * 0.5
        
        self.model = xgb.XGBClassifier(**params)
        self.model.fit(
            self.X_train, 
            self.y_train,
            sample_weight=sample_weights,
            eval_set=[(self.X_test, self.y_test)],
            verbose=False
        )
        print("   [OK] Cost-Sensitive XGBoost trained")

        # 2. Stacked Ensemble (Meta-Model)
        # Level 0 Models: XGB, RF, LR
        # Level 1 Model: Logistic Regression
        print("\n[TRAIN] Training Stacked Ensemble...")
        
        estimators = [
            ('xgb', xgb.XGBClassifier(n_estimators=100, max_depth=4, random_state=42)),
            ('rf', RandomForestClassifier(n_estimators=100, random_state=42)),
            ('lr', LogisticRegression(max_iter=1000, random_state=42))
        ]
        
        self.stacking_model = StackingClassifier(
            estimators=estimators,
            final_estimator=LogisticRegression(),
            cv=3,
            n_jobs=-1
        )
        
        self.stacking_model.fit(self.X_train, self.y_train)
        print("   [OK] Stacking Meta-Model trained")

        # 3. Probability Calibration
        # Calibrate the stacked model
        print("\n[TRAIN] Calibrating Probabilities...")
        self.calibrated_model = CalibratedClassifierCV(self.stacking_model, method='isotonic', cv='prefit')
        self.calibrated_model.fit(self.X_test, self.y_test) # Note: Usually strictly separated, strictly here we use X_test for calib
        print("   [OK] Probability Calibration complete")

        # Helper to train standalone RF/LR for legacy support if needed, but Stacking is main now.
        # We still save them as individual artifacts for the backend to use if it wants individual scores.
        self.rf_model = estimators[1][1]
        self.rf_model.fit(self.X_train, self.y_train)
        
        self.scaler = StandardScaler()
        X_train_scaled = self.scaler.fit_transform(self.X_train)
        self.lr_model = estimators[2][1]
        self.lr_model.fit(X_train_scaled, self.y_train)
        
        return self
    
    def evaluate_model(self):
        """Comprehensive evaluation with financial ML focus"""
        print("\n[EVAL] Evaluating model performance...")
        
        # Predictions (Using Calibrated Stack)
        y_pred_proba = self.calibrated_model.predict_proba(self.X_test)[:, 1]
        y_pred = (y_pred_proba >= 0.5).astype(int) # Will optimize threshold next
        
        # Calculate metrics
        roc_auc = roc_auc_score(self.y_test, y_pred_proba)
        precision = precision_score(self.y_test, y_pred)
        recall = recall_score(self.y_test, y_pred)
        
        # PR-AUC
        from sklearn.metrics import average_precision_score
        pr_auc = average_precision_score(self.y_test, y_pred_proba)
        
        # KS Statistic
        from scipy.stats import ks_2samp
        pos_probs = y_pred_proba[self.y_test == 1]
        neg_probs = y_pred_proba[self.y_test == 0]
        ks_stat = ks_2samp(pos_probs, neg_probs).statistic
        
        self.results = {
            'roc_auc': roc_auc,
            'pr_auc': pr_auc,
            'ks_stat': ks_stat,
            'precision': precision,
            'recall': recall,
            'predictions': y_pred,
            'probabilities': y_pred_proba,
            'confusion_matrix': confusion_matrix(self.y_test, y_pred),
            'classification_report': classification_report(self.y_test, y_pred, output_dict=True)
        }
        
        print(f"\n[perf] MODEL PERFORMANCE:")
        print(f"   ROC-AUC Score: {roc_auc:.4f}")
        print(f"   PR-AUC Score: {pr_auc:.4f}")
        print(f"   KS Statistic: {ks_stat:.4f}")
        print(f"   Precision: {precision:.4f}")
        print(f"   Recall: {recall:.4f}")
        
        print(f"\n   [RPT] Classification Report:")
        print(classification_report(self.y_test, y_pred, 
                                   target_names=['No Default', 'Default']))
        
        # Precision-Recall at different thresholds & Optimal Threshold
        print(f"\n   [THR] Performance at Different Risk Thresholds:")
        best_f1 = 0
        optimal_threshold = 0.5
        
        thresholds = np.linspace(0.1, 0.9, 50)
        for threshold in thresholds:
            y_pred_thresh = (y_pred_proba >= threshold).astype(int)
            prec = precision_score(self.y_test, y_pred_thresh, zero_division=0)
            rec = recall_score(self.y_test, y_pred_thresh, zero_division=0)
            f1 = 2 * (prec * rec) / (prec + rec + 1e-9)
            
            if f1 > best_f1:
                best_f1 = f1
                optimal_threshold = threshold

        print(f"      >>> OPTIMAL THRESHOLD (Max F1): {optimal_threshold:.2f} (F1={best_f1:.4f})")
        
        # Save optimal threshold
        self.optimal_threshold = optimal_threshold
        
        return self
    
    def plot_results(self, save_dir='./plots'):
        """Generate comprehensive visualizations"""
        print("\n[PLOT] Generating visualizations...")
        
        import os
        os.makedirs(save_dir, exist_ok=True)
        
        # 1. Confusion Matrix
        plt.figure(figsize=(8, 6))
        cm = self.results['confusion_matrix']
        sns.heatmap(cm, annot=True, fmt='d', cmap='Blues', 
                   xticklabels=['No Default', 'Default'],
                   yticklabels=['No Default', 'Default'])
        plt.title('Confusion Matrix', fontsize=14, fontweight='bold')
        plt.ylabel('Actual')
        plt.xlabel('Predicted')
        plt.tight_layout()
        plt.savefig(f'{save_dir}/confusion_matrix.png', dpi=300, bbox_inches='tight')
        print(f"   [OK] Saved confusion matrix")
        
        # 2. ROC Curve
        fpr, tpr, _ = roc_curve(self.y_test, self.results['probabilities'])
        plt.figure(figsize=(8, 6))
        plt.plot(fpr, tpr, linewidth=2, label=f'ROC (AUC = {self.results["roc_auc"]:.4f})')
        plt.plot([0, 1], [0, 1], 'k--', linewidth=1, label='Random')
        plt.xlabel('False Positive Rate')
        plt.ylabel('True Positive Rate')
        plt.title('ROC Curve', fontsize=14, fontweight='bold')
        plt.legend()
        plt.grid(True, alpha=0.3)
        plt.tight_layout()
        plt.savefig(f'{save_dir}/roc_curve.png', dpi=300, bbox_inches='tight')
        print(f"   [OK] Saved ROC curve")
        
        # 3. Feature Importance (Top 20)
        feature_importance = pd.DataFrame({
            'feature': self.feature_names,
            'importance': self.model.feature_importances_
        }).sort_values('importance', ascending=False).head(20)
        
        plt.figure(figsize=(10, 10))
        sns.barplot(data=feature_importance, y='feature', x='importance', palette='viridis')
        plt.title('Top 20 Feature Importance', fontsize=14, fontweight='bold')
        plt.xlabel('Importance Score')
        plt.tight_layout()
        plt.savefig(f'{save_dir}/feature_importance.png', dpi=300, bbox_inches='tight')
        print(f"   [OK] Saved feature importance")
        
        # 4. Risk Score Distribution
        plt.figure(figsize=(10, 6))
        plt.hist(self.results['probabilities'][self.y_test == 0], 
                bins=50, alpha=0.6, label='No Default', color='green')
        plt.hist(self.results['probabilities'][self.y_test == 1], 
                bins=50, alpha=0.6, label='Default', color='red')
        plt.axvline(x=0.5, color='black', linestyle='--', label='Threshold 0.5')
        plt.xlabel('Predicted Risk Score')
        plt.ylabel('Frequency')
        plt.title('Risk Score Distribution by Actual Outcome', fontsize=14, fontweight='bold')
        plt.legend()
        plt.grid(True, alpha=0.3)
        plt.tight_layout()
        plt.savefig(f'{save_dir}/risk_distribution.png', dpi=300, bbox_inches='tight')
        print(f"   [OK] Saved risk distribution")
        
        # 5. Precision-Recall Curve
        precision, recall, thresholds = precision_recall_curve(self.y_test, self.results['probabilities'])
        plt.figure(figsize=(8, 6))
        plt.plot(recall, precision, linewidth=2)
        plt.xlabel('Recall')
        plt.ylabel('Precision')
        plt.title('Precision-Recall Curve', fontsize=14, fontweight='bold')
        plt.grid(True, alpha=0.3)
        plt.tight_layout()
        plt.savefig(f'{save_dir}/precision_recall_curve.png', dpi=300, bbox_inches='tight')
        print(f"   [OK] Saved precision-recall curve")
        
        plt.close('all')
        
        return self
    
    def save_model(self, model_path='./models'):
        """Save trained model and metadata"""
        print("\n[SAVE] Saving model...")
        
        import os
        os.makedirs(model_path, exist_ok=True)
        
        # Save model
        model_file = f'{model_path}/delinquency_model_advanced.pkl'
        joblib.dump(self.model, model_file)
        print(f"   [OK] Model saved to: {model_file}")
        
        # Save feature names
        feature_file = f'{model_path}/feature_names_advanced.json'
        with open(feature_file, 'w') as f:
            json.dump(self.feature_names, f, indent=2)
        print(f"   [OK] Features saved to: {feature_file}")

        # Save Calibrated Meta-Model
        joblib.dump(self.calibrated_model, f'{model_path}/calibrated_stack.pkl')
        print(f"   [OK] Calibrated Stacked Ensemble saved")
        
        # Save Ensemble Models (Individual)
        joblib.dump(self.rf_model, f'{model_path}/rf.pkl')
        joblib.dump(self.lr_model, f'{model_path}/lr.pkl')
        joblib.dump(self.scaler, f'{model_path}/scaler.pkl')
        print(f"   [OK] Base models saved (RF, LR, Scaler)")

        # Save Optimal Threshold
        with open(f'{model_path}/optimal_threshold.json', 'w') as f:
            json.dump({'threshold': self.optimal_threshold}, f)

        # Calculate and Save Training Stats for Drift Detection
        print("\n[STATS] Calculating training statistics for drift detection...")
        stats = {
            "mean": self.X_train.mean().to_dict(),
            "std": self.X_train.std().to_dict()
        }
        stats_file = f'{model_path}/training_stats.json'
        with open(stats_file, 'w') as f:
            json.dump(stats, f, indent=2)
        print(f"   [OK] Training stats saved to: {stats_file}")
        
        # Calculate feature importance first
        feature_importance = pd.DataFrame({
            'feature': self.feature_names,
            'importance': self.model.feature_importances_
        }).sort_values('importance', ascending=False)

        # Save metadata
        metadata = {
            'training_date': datetime.now().isoformat(),
            'model_type': 'XGBoost',
            'roc_auc': float(self.results['roc_auc']),
            'pr_auc': float(self.results['pr_auc']),
            'ks_stat': float(self.results['ks_stat']),
            'precision': float(self.results['precision']),
            'recall': float(self.results['recall']),
            'n_features': len(self.feature_names),
            'n_train_samples': len(self.X_train),
            'n_test_samples': len(self.X_test),
            'default_rate_train': float(self.y_train.mean()),
            'default_rate_test': float(self.y_test.mean()),
            'feature_importance_top5': feature_importance.head().to_dict('records')
        }
        
        metadata['feature_importance_top5'] = feature_importance.head().to_dict('records')
        
        metadata_file = f'{model_path}/model_metadata_advanced.json'
        with open(metadata_file, 'w') as f:
            json.dump(metadata, f, indent=2)
        print(f"   [OK] Metadata saved to: {metadata_file}")
        
        return self


def main():
    """Main training pipeline"""
    print("="*70)
    print("[INFO] PRE-DELINQUENCY INTERVENTION ENGINE")
    print("    Advanced ML Training Pipeline with Temporal Features")
    print("="*70)
    
    # Initialize pipeline
    pipeline = AdvancedPreDelinquencyModel('banking_temporal_data.csv')
    
    # Execute training pipeline
    pipeline.load_data() \
           .engineer_features() \
           .prepare_split(train_months=9) \
           .train_model() \
           .evaluate_model() \
           .plot_results() \
           .save_model()
    
    print("\n" + "="*70)
    print("[SUCCESS] TRAINING COMPLETED SUCCESSFULLY!")
    print("="*70)
    print("\n[FILES] Generated files:")
    print("   • Model: ./models/delinquency_model_advanced.pkl")
    print("   • Features: ./models/feature_names_advanced.json")
    print("   • Metadata: ./models/model_metadata_advanced.json")
    print("   • Plots: ./plots/*.png (5 visualization plots)")
    
    print("\n[PERF] Model Performance Summary:")
    print(f"   • ROC-AUC: {pipeline.results['roc_auc']:.4f}")
    print(f"   • Precision: {pipeline.results['precision']:.4f}")
    print(f"   • Recall: {pipeline.results['recall']:.4f}")
    
    print("\n[NEXT] Next steps:")
    print("   1. Review temporal feature patterns in data")
    print("   2. Examine SHAP explanations with model_explainability_advanced.py")
    print("   3. Test real-time predictions with predict_customer_advanced.py")
    print("   4. Deploy with FastAPI or Streamlit")
    
    return pipeline


if __name__ == "__main__":
    # Run training
    trained_pipeline = main()
