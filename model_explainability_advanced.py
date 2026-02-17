"""
Advanced SHAP Explainability Module
Provides detailed explanations for temporal model predictions with risk drivers
"""

import pandas as pd
import numpy as np
import shap
import matplotlib.pyplot as plt
import joblib
import json
import sys
import os

# Import the feature engineering class
try:
    from train_model_advanced import AdvancedPreDelinquencyModel
except ImportError:
    print("[WARN] Could not import train_model_advanced. Feature engineering might fail.")

class AdvancedModelExplainer:
    """
    Generate comprehensive SHAP explanations for temporal model
    """
    
    def __init__(self, model_path='./models/delinquency_model_advanced.pkl',
                 feature_names_path='./models/feature_names_advanced.json'):
        """Load model and initialize explainer"""
        print("[INFO] Loading advanced model for explainability...")
        
        self.model = joblib.load(model_path)
        
        with open(feature_names_path, 'r') as f:
            self.feature_names = json.load(f)
        
        # Create SHAP explainer
        self.explainer = shap.TreeExplainer(self.model)
        
        print("   [OK] SHAP explainer initialized")
        print(f"   [OK] Features: {len(self.feature_names)}")
    
    def explain_dataset(self, X_test, save_dir='./plots'):
        """
        Generate SHAP summary plots for entire test set
        
        Parameters:
        - X_test: Test dataset (DataFrame or numpy array)
        """
        print("\n[INFO] Generating SHAP explanations for test set...")
        
        # Calculate SHAP values
        shap_values = self.explainer.shap_values(X_test)
        
        # Summary plot (global feature importance)
        plt.figure(figsize=(12, 10))
        shap.summary_plot(shap_values, X_test, 
                         feature_names=self.feature_names,
                         show=False, max_display=20)
        plt.title('SHAP Feature Importance Summary (Top 20)', fontsize=14, fontweight='bold')
        plt.tight_layout()
        plt.savefig(f'{save_dir}/shap_summary_advanced.png', dpi=300, bbox_inches='tight')
        print(f"   [OK] Saved SHAP summary plot")
        
        # Bar plot (mean absolute SHAP values)
        plt.figure(figsize=(12, 10))
        shap.summary_plot(shap_values, X_test, 
                         feature_names=self.feature_names,
                         plot_type='bar', show=False, max_display=20)
        plt.title('Mean SHAP Value by Feature (Top 20)', fontsize=14, fontweight='bold')
        plt.tight_layout()
        plt.savefig(f'{save_dir}/shap_bar_advanced.png', dpi=300, bbox_inches='tight')
        print(f"   [OK] Saved SHAP bar plot")
        
        plt.close('all')
        
        return shap_values
    
    def explain_customer(self, customer_data, customer_id=None):
        """
        Explain prediction for a single customer with detailed risk drivers
        
        Parameters:
        - customer_data: dict or DataFrame with customer features
        - customer_id: optional customer identifier
        
        Returns:
        - explanation: dict with risk score and detailed drivers
        """
        
        # Convert to DataFrame if dict
        if isinstance(customer_data, dict):
            df = pd.DataFrame([customer_data])
        else:
            df = customer_data
        
        # Ensure features are in correct order
        df = df[self.feature_names]
        
        # Make prediction
        risk_score = self.model.predict_proba(df)[:, 1][0]
        
        # Calculate SHAP values
        shap_values = self.explainer.shap_values(df)
        
        # Get feature contributions
        feature_contributions = pd.DataFrame({
            'feature': self.feature_names,
            'value': df.iloc[0].values,
            'shap_value': shap_values[0]
        })
        
        # Sort by absolute SHAP value
        feature_contributions['abs_shap'] = abs(feature_contributions['shap_value'])
        top_drivers = feature_contributions.nlargest(10, 'abs_shap')
        
        # Categorize drivers by type
        driver_categories = {
            'Income Stress': [],
            'Liquidity Stress': [],
            'Credit Risk': [],
            'Behavioral Shift': [],
            'Payment Health': []
        }
        
        for _, row in top_drivers.iterrows():
            feature = row['feature']
            impact = row['shap_value']
            value = row['value']
            
            # Categorize feature
            if any(x in feature for x in ['income', 'salary']):
                category = 'Income Stress'
            elif any(x in feature for x in ['balance', 'liquidity', 'savings']):
                category = 'Liquidity Stress'
            elif any(x in feature for x in ['credit', 'utilization']):
                category = 'Credit Risk'
            elif any(x in feature for x in ['discretionary', 'essential', 'atm', 'lending']):
                category = 'Behavioral Shift'
            elif any(x in feature for x in ['autodebit', 'payment', 'utility']):
                category = 'Payment Health'
            else:
                category = 'Payment Health'
            
            driver_categories[category].append({
                'feature': feature,
                'value': float(value),
                'impact': float(impact),
                'description': self._get_feature_description(feature, value, impact)
            })
        
        # Create explanation
        explanation = {
            'customer_id': customer_id,
            'risk_score': float(risk_score),
            'risk_level': self._get_risk_level(risk_score),
            'risk_category': self._get_risk_category(risk_score),
            'top_drivers': [
                {
                    'feature': row['feature'],
                    'value': float(row['value']),
                    'impact': float(row['shap_value']),
                    'description': self._get_feature_description(row['feature'], row['value'], row['shap_value'])
                }
                for _, row in top_drivers.head(5).iterrows()
            ],
            'driver_categories': {k: v for k, v in driver_categories.items() if v},
            'risk_trend': self._assess_risk_trend(feature_contributions),
            'recommended_action': self._get_intervention_recommendation(risk_score, driver_categories)
        }
        
        return explanation
    
    def _get_risk_level(self, risk_score):
        """Convert risk score to categorical level"""
        if risk_score >= 0.75:
            return "High"
        elif risk_score >= 0.50:
            return "Medium"
        elif risk_score >= 0.25:
            return "Low"
        else:
            return "Very Low"
    
    def _get_risk_category(self, risk_score):
        """More granular risk categorization"""
        if risk_score >= 0.85:
            return "Critical - Immediate Intervention Required"
        elif risk_score >= 0.75:
            return "High - Urgent Attention Needed"
        elif risk_score >= 0.60:
            return "Elevated - Proactive Outreach"
        elif risk_score >= 0.40:
            return "Moderate - Monitor Closely"
        elif risk_score >= 0.25:
            return "Low - Routine Monitoring"
        else:
            return "Very Low - Healthy Account"
    
    def _assess_risk_trend(self, feature_contributions):
        """Assess if risk is increasing or decreasing based on trend features"""
        trend_features = feature_contributions[
            feature_contributions['feature'].str.contains('trend|slope|change_pct')
        ]
        
        if len(trend_features) == 0:
            return "Stable"
        
        avg_trend_impact = trend_features['shap_value'].mean()
        
        if avg_trend_impact > 0.05:
            return "Rapidly Deteriorating"
        elif avg_trend_impact > 0.02:
            return "Gradually Worsening"
        elif avg_trend_impact < -0.05:
            return "Improving"
        else:
            return "Stable"
    
    def _get_feature_description(self, feature, value, impact):
        """Generate human-readable description of feature"""
        
        # Impact direction
        direction = "increases" if impact > 0 else "decreases"
        severity = "significantly" if abs(impact) > 0.1 else "moderately"
        
        descriptions = {
            # Income features
            'salary_delay_days': f"Salary delayed by {value:.0f} days ({severity} {direction} risk)",
            'income_variance_6m': f"Income variability at {value:.2%} ({severity} {direction} risk)",
            'income_drop_pct': f"Income dropped {value*100:.1f}% ({severity} {direction} risk)",
            
            # Liquidity features
            'balance_change_pct': f"Balance changed {value*100:.1f}% ({severity} {direction} risk)",
            'savings_drawdown_ratio': f"{value*100:.1f}% of savings withdrawn ({severity} {direction} risk)",
            'liquidity_buffer_ratio': f"Liquidity buffer at {value:.2f}x monthly obligations ({severity} {direction} risk)",
            
            # Credit features
            'credit_utilization': f"Credit utilization at {value*100:.1f}% ({severity} {direction} risk)",
            'credit_utilization_trend': f"Credit usage trending {value*100:+.1f}% ({severity} {direction} risk)",
            'min_payment_only_streak': f"{value:.0f} months of minimum payments only ({severity} {direction} risk)",
            'failed_autodebit_count': f"{value:.0f} failed auto-debits recently ({severity} {direction} risk)",
            
            # Behavioral features
            'discretionary_spend_change_pct': f"Discretionary spending changed {value*100:.1f}% ({severity} {direction} risk)",
            'essential_spend_increase_pct': f"Essential spending up {value*100:.1f}% ({severity} {direction} risk)",
            'atm_withdrawal_spike_pct': f"ATM withdrawals spiked {value*100:.1f}% ({severity} {direction} risk)",
            'lending_app_payment_count': f"{value:.0f} payments to lending apps ({severity} {direction} risk)",
            
            # Trend features
            'balance_trend_slope': f"Balance trending {('down' if value < 0 else 'up')} ({severity} {direction} risk)",
            'credit_util_slope': f"Credit usage trending {('up' if value > 0 else 'down')} ({severity} {direction} risk)",
            'expense_volatility_30d': f"Expense volatility at {value:.2f} ({severity} {direction} risk)",
            
            # Composite
            'financial_stress_score': f"Financial stress score: {value:.2f}/1.0 ({severity} {direction} risk)",
            
            # Derived
            'income_to_expense_ratio': f"Income-to-expense ratio: {value:.2f}x ({severity} {direction} risk)",
            'emi_to_income_ratio': f"EMI burden at {value*100:.1f}% of income ({severity} {direction} risk)",
            'cashflow_health': f"Cashflow health at {value*100:.1f}% ({severity} {direction} risk)",
        }
        
        return descriptions.get(feature, f"{feature} = {value:.3f} ({severity} {direction} risk)")
    
    def _get_intervention_recommendation(self, risk_score, driver_categories):
        """Generate personalized intervention recommendation"""
        
        if risk_score >= 0.75:
            urgency = "URGENT"
            actions = []
            
            # Income stress
            if driver_categories.get('Income Stress'):
                actions.append("Offer EMI schedule aligned with salary date")
                actions.append("Provide income smoothing support")
            
            # Liquidity stress
            if driver_categories.get('Liquidity Stress'):
                actions.append("Offer payment holiday (1-2 months)")
                actions.append("Suggest emergency fund planning")
            
            # Credit risk
            if driver_categories.get('Credit Risk'):
                actions.append("Offer credit counseling")
                actions.append("Discuss EMI restructuring options")
            
            # Behavioral
            if driver_categories.get('Behavioral Shift'):
                actions.append("Financial wellness check-in")
                actions.append("Budget planning support")
            
            if not actions:
                actions = ["Immediate outreach for financial review", "Offer flexible payment options"]
            
            return {
                'urgency': urgency,
                'primary_action': actions[0] if actions else "Contact customer immediately",
                'all_recommended_actions': actions,
                'contact_channel': 'Phone call from relationship manager',
                'timeline': 'Within 24 hours'
            }
        
        elif risk_score >= 0.50:
            return {
                'urgency': 'HIGH',
                'primary_action': 'Proactive outreach to discuss financial health',
                'all_recommended_actions': [
                    'Schedule financial review call',
                    'Provide information on support programs',
                    'Offer budgeting tools and resources'
                ],
                'contact_channel': 'Email + SMS',
                'timeline': 'Within 3-5 days'
            }
        
        elif risk_score >= 0.25:
            return {
                'urgency': 'MODERATE',
                'primary_action': 'Send wellness check and resources',
                'all_recommended_actions': [
                    'Automated financial health notification',
                    'Provide budgeting tips',
                    'Offer optional financial advisor consultation'
                ],
                'contact_channel': 'Email',
                'timeline': 'Within 1 week'
            }
        
        else:
            return {
                'urgency': 'LOW',
                'primary_action': 'Routine monitoring',
                'all_recommended_actions': [
                    'Continue regular monitoring',
                    'Maintain positive customer engagement'
                ],
                'contact_channel': 'None required',
                'timeline': 'Routine schedule'
            }
    
    def print_detailed_explanation(self, explanation):
        """Pretty print detailed explanation"""
        
        print("\n" + "="*80)
        print("DETAILED RISK ASSESSMENT REPORT")
        print("="*80)
        
        print(f"\n[INFO] Customer: {explanation.get('customer_id', 'Unknown')}")
        
        print(f"\nRISK ASSESSMENT:")
        print(f"   Score: {explanation['risk_score']:.4f} ({explanation['risk_score']*100:.2f}%)")
        print(f"   Level: {explanation['risk_level']}")
        print(f"   Category: {explanation['risk_category']}")
        print(f"   Trend: {explanation['risk_trend']}")
        
        print(f"\nTOP RISK DRIVERS:")
        for i, driver in enumerate(explanation['top_drivers'], 1):
            print(f"   {i}. {driver['description']}")
        
        print(f"\nRISK BREAKDOWN BY CATEGORY:")
        for category, drivers in explanation['driver_categories'].items():
            if drivers:
                print(f"\n   {category}:")
                for driver in drivers[:2]:  # Show top 2 per category
                    print(f"      - {driver['description']}")
        
        recommendation = explanation['recommended_action']
        print(f"\nRECOMMENDED INTERVENTION:")
        print(f"   Urgency: {recommendation['urgency']}")
        print(f"   Primary Action: {recommendation['primary_action']}")
        print(f"   Timeline: {recommendation['timeline']}")
        print(f"   Contact Channel: {recommendation['contact_channel']}")
        
        if len(recommendation['all_recommended_actions']) > 1:
            print(f"\n   Additional Actions:")
            for action in recommendation['all_recommended_actions'][1:]:
                print(f"      - {action}")
        
        print("\n" + "="*80)


def demo_advanced_explainability():
    """Demo advanced explainability features"""
    print("="*80)
    print("[INFO] ADVANCED SHAP EXPLAINABILITY DEMO")
    print("="*80)
    
    # Load test data
    # Load and feature engineer the data
    print("[INFO] Loading and engineering features...")
    pipeline = AdvancedPreDelinquencyModel('banking_temporal_data.csv')
    pipeline.load_data()
    pipeline.engineer_features()
    df = pipeline.df
    
    # Filter for test set (last few months)
    df = df[df['month_index'] >= 9]
    
    # Initialize explainer
    explainer = AdvancedModelExplainer()
    
    # Load feature names
    with open('./models/feature_names_advanced.json', 'r') as f:
        feature_names = json.load(f)
    
    # Example: High-risk customer
    print("\n[INFO] Example: High-Risk Customer Analysis")
    high_risk_idx = df[df['will_default_next_month'] == 1].index[0]
    customer_data = df.loc[high_risk_idx, feature_names].to_dict()
    
    explanation = explainer.explain_customer(customer_data, customer_id=f"CUST_{df.loc[high_risk_idx, 'customer_id']}")
    explainer.print_detailed_explanation(explanation)
    
    print("\n" + "="*80)
    print("[SUCCESS] Advanced explainability demo completed!")
    print("="*80)


if __name__ == "__main__":
    demo_advanced_explainability()
