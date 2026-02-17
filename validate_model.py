"""
Model Validation & Testing Guide
Complete checklist to verify your ML model is working properly
"""

import pandas as pd
import numpy as np
import joblib
import json
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.metrics import roc_auc_score, confusion_matrix, classification_report
import os
import sys

# Import the feature engineering class
try:
    from train_model_advanced import AdvancedPreDelinquencyModel
except ImportError:
    # If not found (e.g. running from different dir), we define a dummy wrapper or fail
    print("[WARN] Could not import train_model_advanced. Feature engineering might fail.")

class ModelValidator:
    """
    Comprehensive model validation toolkit
    """
    
    def __init__(self, model_path='./models/delinquency_model_advanced.pkl',
                 data_path='banking_temporal_data.csv'):
        """Initialize validator"""
        print("[INFO] MODEL VALIDATION TOOLKIT")
        print("="*70)
        
        # Load model
        try:
            if os.path.exists(model_path):
                self.model = joblib.load(model_path)
                print("[OK] Model loaded successfully")
            else:
                print(f"[FAIL] Model file not found at {model_path}")
                self.model = None
        except Exception as e:
            print(f"[FAIL] Failed to load model: {e}")
            self.model = None
            return
        
        # Load data
        try:
            if os.path.exists(data_path):
                # Load and engineer features using the training pipeline class
                print("[INFO] Loading and engineering features...")
                try:
                    pipeline = AdvancedPreDelinquencyModel(data_path)
                    pipeline.load_data()
                    pipeline.engineer_temporal_features()
                    self.df = pipeline.df
                    print("[OK] Data loaded and features engineered successfully")
                except Exception as e:
                     print(f"[FAIL] Feature engineering failed: {e}. Falling back to raw data.")
                     self.df = pd.read_csv(data_path)
            else:
                print(f"[FAIL] Data file not found at {data_path}")
                self.df = None
        except Exception as e:
            print(f"[FAIL] Failed to load data: {e}")
            self.df = None
            return
        
        print("="*70)
    
    def run_all_checks(self):
        """Run all validation checks"""
        print("\n[START] RUNNING COMPLETE VALIDATION SUITE\n")
        
        results = {}
        
        # Check 1: Model exists and loads
        results['model_loads'] = self.check_model_loads()
        
        if not results['model_loads']:
            print("[FAIL] Critical failure: Model not loaded. Aborting further checks.")
            return results

        # Check 2: Model can make predictions
        results['can_predict'] = self.check_prediction_capability()
        
        # Check 3: Check output format
        results['output_format'] = self.check_output_format()
        
        # Check 4: Performance metrics
        results['performance'] = self.check_performance_metrics()
        
        # Check 5: Prediction distribution
        results['predictions'] = self.check_prediction_distribution()
        
        # Check 6: Feature importance
        results['features'] = self.check_feature_importance()
        
        # Check 7: Sanity checks
        results['sanity'] = self.run_sanity_checks()
        
        # Check 8: Edge cases
        results['edge_cases'] = self.test_edge_cases()
        
        # Summary
        self.print_validation_summary(results)
        
        return results
    
    def check_model_loads(self):
        """Check 1: Model exists and loads properly"""
        print("\n" + "="*70)
        print("CHECK 1: MODEL LOADING")
        print("="*70)
        
        if self.model is None:
            print("[FAIL] FAIL: Model failed to load")
            return False
        
        print("[OK] PASS: Model loaded successfully")
        print(f"   Model type: {type(self.model).__name__}")
        print(f"   Model has predict method: {hasattr(self.model, 'predict')}")
        print(f"   Model has predict_proba method: {hasattr(self.model, 'predict_proba')}")
        
        return True
    
    def check_prediction_capability(self):
        """Check 2: Model can make predictions"""
        print("\n" + "="*70)
        print("CHECK 2: PREDICTION CAPABILITY")
        print("="*70)
        
        if self.model is None or self.df is None:
            print("[FAIL] FAIL: Model or data not available")
            return False
        
        try:
            # Get test data
            test_df = self.df[self.df['month_index'] >= 9].head(10)
            
            # Load feature names
            with open('./models/feature_names_advanced.json', 'r') as f:
                feature_names = json.load(f)
            
            # Prepare features
            X_test = test_df[feature_names]
            
            # Try prediction
            predictions = self.model.predict(X_test)
            probabilities = self.model.predict_proba(X_test)
            
            print("[OK] PASS: Model can make predictions")
            print(f"   Test samples: {len(X_test)}")
            print(f"   Predictions shape: {predictions.shape}")
            print(f"   Probabilities shape: {probabilities.shape}")
            print(f"   Sample predictions: {predictions[:5]}")
            print(f"   Sample probabilities: {probabilities[:5, 1]}")
            
            return True
            
        except Exception as e:
            print(f"[FAIL] FAIL: Prediction failed - {e}")
            return False
    
    def check_output_format(self):
        """Check 3: Output format is correct"""
        print("\n" + "="*70)
        print("CHECK 3: OUTPUT FORMAT")
        print("="*70)
        
        try:
            test_df = self.df[self.df['month_index'] >= 9].head(5)
            
            with open('./models/feature_names_advanced.json', 'r') as f:
                feature_names = json.load(f)
            
            X_test = test_df[feature_names]
            
            # Check predictions
            predictions = self.model.predict(X_test)
            probabilities = self.model.predict_proba(X_test)
            
            # Validate format
            checks = {
                'predictions_binary': all(p in [0, 1] for p in predictions),
                'probabilities_range': all(0 <= p <= 1 for p in probabilities[:, 1]),
                'probabilities_sum_to_1': all(abs(p.sum() - 1) < 0.01 for p in probabilities),
                'correct_shape': probabilities.shape[1] == 2
            }
            
            all_pass = all(checks.values())
            
            if all_pass:
                print("[OK] PASS: Output format is correct")
            else:
                print("[FAIL] FAIL: Output format issues detected")
            
            for check, result in checks.items():
                status = "[OK]" if result else "[FAIL]"
                print(f"   {status} {check}")
            
            return all_pass
            
        except Exception as e:
            print(f"[FAIL] FAIL: Output format check failed - {e}")
            return False
    
    def check_performance_metrics(self):
        """Check 4: Model performance is acceptable"""
        print("\n" + "="*70)
        print("CHECK 4: PERFORMANCE METRICS")
        print("="*70)
        
        try:
            # Get test data
            test_df = self.df[self.df['month_index'] >= 9]
            
            with open('./models/feature_names_advanced.json', 'r') as f:
                feature_names = json.load(f)
            
            X_test = test_df[feature_names]
            y_test = test_df['will_default_next_month']
            
            # Make predictions
            predictions = self.model.predict(X_test)
            probabilities = self.model.predict_proba(X_test)[:, 1]
            
            # Calculate metrics
            roc_auc = roc_auc_score(y_test, probabilities)
            cm = confusion_matrix(y_test, predictions)
            
            # Thresholds for acceptance
            thresholds = {
                'ROC-AUC': 0.75,  # Minimum acceptable
                'Target': 0.80    # Good performance
            }
            
            # Determine status
            if roc_auc >= thresholds['Target']:
                status = "[OK] EXCELLENT"
            elif roc_auc >= thresholds['ROC-AUC']:
                status = "[OK] PASS (Acceptable)"
            else:
                status = "[FAIL] FAIL (Too low)"
            
            print(f"{status}: ROC-AUC = {roc_auc:.4f}")
            print(f"   Minimum acceptable: {thresholds['ROC-AUC']}")
            print(f"   Target performance: {thresholds['Target']}")
            
            print(f"\n   Confusion Matrix:")
            print(f"   {cm}")
            
            print(f"\n   Classification Report:")
            report = classification_report(y_test, predictions, 
                                          target_names=['No Default', 'Default'])
            print(report)
            
            return roc_auc >= thresholds['ROC-AUC']
            
        except Exception as e:
            print(f"[FAIL] FAIL: Performance check failed - {e}")
            return False
    
    def check_prediction_distribution(self):
        """Check 5: Predictions have reasonable distribution"""
        print("\n" + "="*70)
        print("CHECK 5: PREDICTION DISTRIBUTION")
        print("="*70)
        
        try:
            test_df = self.df[self.df['month_index'] >= 9]
            
            with open('./models/feature_names_advanced.json', 'r') as f:
                feature_names = json.load(f)
            
            X_test = test_df[feature_names]
            probabilities = self.model.predict_proba(X_test)[:, 1]
            
            # Analyze distribution
            stats = {
                'mean': probabilities.mean(),
                'median': np.median(probabilities),
                'min': probabilities.min(),
                'max': probabilities.max(),
                'std': probabilities.std()
            }
            
            # Check for issues
            issues = []
            
            if stats['max'] - stats['min'] < 0.1:
                issues.append("Model predictions have very low variance")
            
            if stats['mean'] < 0.01 or stats['mean'] > 0.99:
                issues.append(f"Mean prediction ({stats['mean']:.3f}) is extreme")
            
            if len(np.unique(probabilities)) < 5:
                issues.append("Too few unique prediction values")
            
            if not issues:
                print("[OK] PASS: Prediction distribution looks healthy")
            else:
                print("[WARN]  WARNING: Potential issues detected")
            
            print(f"\n   Distribution Statistics:")
            for key, value in stats.items():
                print(f"   {key.capitalize()}: {value:.4f}")
            
            if issues:
                print(f"\n   Issues found:")
                for issue in issues:
                    print(f"   • {issue}")
            
            # Show distribution by risk level
            risk_levels = {
                'Very Low (0.0-0.25)': ((probabilities >= 0.0) & (probabilities < 0.25)).sum(),
                'Low (0.25-0.50)': ((probabilities >= 0.25) & (probabilities < 0.50)).sum(),
                'Medium (0.50-0.75)': ((probabilities >= 0.50) & (probabilities < 0.75)).sum(),
                'High (0.75-1.0)': (probabilities >= 0.75).sum()
            }
            
            print(f"\n   Distribution by Risk Level:")
            for level, count in risk_levels.items():
                pct = count / len(probabilities) * 100
                print(f"   {level}: {count} ({pct:.1f}%)")
            
            return len(issues) == 0
            
        except Exception as e:
            print(f"[FAIL] FAIL: Distribution check failed - {e}")
            return False
    
    def check_feature_importance(self):
        """Check 6: Feature importance makes sense"""
        print("\n" + "="*70)
        print("CHECK 6: FEATURE IMPORTANCE")
        print("="*70)
        
        try:
            with open('./models/feature_names_advanced.json', 'r') as f:
                feature_names = json.load(f)
            
            # Get feature importance
            importance = self.model.feature_importances_
            
            # Create DataFrame
            importance_df = pd.DataFrame({
                'feature': feature_names,
                'importance': importance
            }).sort_values('importance', ascending=False)
            
            top_10 = importance_df.head(10)
            
            # Check if top features make sense
            expected_important = [
                'salary_delay', 'credit_utilization', 'balance', 
                'financial_stress', 'failed_autodebit', 'savings'
            ]
            
            top_features_str = ' '.join(top_10['feature'].values)
            relevant_count = sum(1 for term in expected_important 
                               if term in top_features_str.lower())
            
            if relevant_count >= 3:
                print("[OK] PASS: Feature importance seems reasonable")
            else:
                print("[WARN]  WARNING: Top features may not align with expectations")
            
            print(f"\n   Top 10 Most Important Features:")
            for i, row in top_10.iterrows():
                print(f"   {row['feature']}: {row['importance']:.4f}")
            
            print(f"\n   Relevant financial features in top 10: {relevant_count}/10")
            
            return relevant_count >= 3
            
        except Exception as e:
            print(f"[FAIL] FAIL: Feature importance check failed - {e}")
            return False
    
    def run_sanity_checks(self):
        """Check 7: Basic sanity checks"""
        print("\n" + "="*70)
        print("CHECK 7: SANITY CHECKS")
        print("="*70)
        
        try:
            with open('./models/feature_names_advanced.json', 'r') as f:
                feature_names = json.load(f)
            
            test_df = self.df[self.df['month_index'] >= 9]
            X_test = test_df[feature_names]
            y_test = test_df['will_default_next_month']
            
            probabilities = self.model.predict_proba(X_test)[:, 1]
            
            checks = {}
            
            # Check 1: High-risk customers should have higher scores
            high_risk = probabilities[y_test == 1].mean()
            low_risk = probabilities[y_test == 0].mean()
            checks['risk_discrimination'] = high_risk > low_risk
            
            print(f"   Risk Score Discrimination:")
            print(f"   {'[OK]' if checks['risk_discrimination'] else '[FAIL]'} Default customers avg: {high_risk:.3f}")
            print(f"   {'[OK]' if checks['risk_discrimination'] else '[FAIL]'} Non-default customers avg: {low_risk:.3f}")
            
            # Check 2: Model shouldn't predict all 0s or all 1s
            predictions = self.model.predict(X_test)
            unique_predictions = len(np.unique(predictions))
            checks['varied_predictions'] = unique_predictions > 1
            
            print(f"\n   Prediction Variety:")
            print(f"   {'[OK]' if checks['varied_predictions'] else '[FAIL]'} Unique predictions: {unique_predictions}")
            
            # Check 3: Probabilities should vary
            prob_variance = probabilities.std()
            checks['probability_variance'] = prob_variance > 0.05
            
            print(f"\n   Probability Variance:")
            print(f"   {'[OK]' if checks['probability_variance'] else '[FAIL]'} Std deviation: {prob_variance:.3f}")
            
            all_pass = all(checks.values())
            
            if all_pass:
                print(f"\n[OK] PASS: All sanity checks passed")
            else:
                print(f"\n[FAIL] FAIL: Some sanity checks failed")
            
            return all_pass
            
        except Exception as e:
            print(f"[FAIL] FAIL: Sanity checks failed - {e}")
            return False
    
    def test_edge_cases(self):
        """Check 8: Test edge cases"""
        print("\n" + "="*70)
        print("CHECK 8: EDGE CASE TESTING")
        print("="*70)
        
        try:
            with open('./models/feature_names_advanced.json', 'r') as f:
                feature_names = json.load(f)
            
            edge_cases = {}
            
            # Edge Case 1: All zeros
            all_zeros = pd.DataFrame([[0] * len(feature_names)], columns=feature_names)
            try:
                pred = self.model.predict_proba(all_zeros)
                edge_cases['all_zeros'] = True
                print(f"   [OK] All zeros: {pred[0, 1]:.3f}")
            except:
                edge_cases['all_zeros'] = False
                print(f"   [FAIL] All zeros: FAILED")
            
            # Edge Case 2: Very high risk values
            high_risk = pd.DataFrame([[0] * len(feature_names)], columns=feature_names)
            high_risk['credit_utilization'] = 0.95
            high_risk['salary_delay_days'] = 15
            high_risk['savings_drawdown_ratio'] = 0.80
            high_risk['failed_autodebit_count'] = 5
            # Important: Set engineered features that model relies on
            if 'financial_stress_score' in feature_names:
                high_risk['financial_stress_score'] = 0.95
            if 'income_variance_6m' in feature_names:
                high_risk['income_variance_6m'] = 0.5
            if 'income_variance' in feature_names:
                high_risk['income_variance'] = 0.5
            if 'salary_day' in feature_names:
                high_risk['salary_day'] = 25  # Late salary
            if 'balance_trend_slope' in feature_names:
                high_risk['balance_trend_slope'] = -1000
            
            try:
                pred = self.model.predict_proba(high_risk)
                edge_cases['high_risk'] = pred[0, 1] > 0.5  # Should be high risk
                print(f"   {'[OK]' if edge_cases['high_risk'] else '[WARN]'} High risk scenario: {pred[0, 1]:.3f}")
            except:
                edge_cases['high_risk'] = False
                print(f"   [FAIL] High risk scenario: FAILED")
            
            # Edge Case 3: Very low risk values
            low_risk = pd.DataFrame([[0] * len(feature_names)], columns=feature_names)
            low_risk['credit_utilization'] = 0.15
            low_risk['salary_delay_days'] = 0
            low_risk['current_balance'] = 50000
            low_risk['liquidity_buffer_ratio'] = 3.0
            
            try:
                pred = self.model.predict_proba(low_risk)
                edge_cases['low_risk'] = pred[0, 1] < 0.5  # Should be low risk
                print(f"   {'[OK]' if edge_cases['low_risk'] else '[WARN]'} Low risk scenario: {pred[0, 1]:.3f}")
            except:
                edge_cases['low_risk'] = False
                print(f"   [FAIL] Low risk scenario: FAILED")
            
            all_pass = all(edge_cases.values())
            
            if all_pass:
                print(f"\n[OK] PASS: All edge cases handled correctly")
            else:
                print(f"\n[WARN]  WARNING: Some edge cases may need attention")
            
            return all_pass
            
        except Exception as e:
            print(f"[FAIL] FAIL: Edge case testing failed - {e}")
            return False
    
    def print_validation_summary(self, results):
        """Print final validation summary"""
        print("\n" + "="*70)
        print("[INFO] VALIDATION SUMMARY")
        print("="*70)
        
        total_checks = len(results)
        passed_checks = sum(1 for v in results.values() if v)
        
        print(f"\n   Total Checks: {total_checks}")
        print(f"   Passed: {passed_checks}")
        print(f"   Failed: {total_checks - passed_checks}")
        print(f"   Pass Rate: {passed_checks/total_checks*100:.1f}%")
        
        print(f"\n   Detailed Results:")
        for check, result in results.items():
            status = "[OK] PASS" if result else "[FAIL] FAIL"
            print(f"   {status}: {check}")
        
        if passed_checks == total_checks:
            print(f"\n[SUCCESS] EXCELLENT! All validation checks passed!")
            print(f"   Your model is working properly and ready to use.")
        elif passed_checks >= total_checks * 0.75:
            print(f"\n[OK] GOOD! Most validation checks passed.")
            print(f"   Review failed checks and address if critical.")
        else:
            print(f"\n[WARN]  WARNING! Multiple validation checks failed.")
            print(f"   Review and fix issues before deployment.")
        
        print("="*70)


def main():
    """Run complete validation"""
    print("\n[INFO] COMPREHENSIVE MODEL VALIDATION")
    print("This will test if your ML model is working properly\n")
    
    validator = ModelValidator()
    
    if validator.model is None or validator.df is None:
        print("\n[FAIL] Cannot run validation - model or data not loaded")
        print("\nTroubleshooting:")
        print("1. Make sure you've run: python train_model_advanced.py")
        print("2. Check that ./models/delinquency_model_advanced.pkl exists")
        print("3. Check that banking_temporal_data.csv exists")
        return
    
    results = validator.run_all_checks()
    
    print("\n[OK] Validation complete! Review the results above.")
    print("\nQuick Reference:")
    print("• ROC-AUC > 0.80 = Excellent")
    print("• ROC-AUC 0.75-0.80 = Good")
    print("• ROC-AUC < 0.75 = Needs improvement")


if __name__ == "__main__":
    main()
