"""
Advanced Real-Time Prediction System
Production-grade risk scoring with temporal feature support
"""

import pandas as pd
import numpy as np
import joblib
import json
from datetime import datetime

class AdvancedRiskPredictor:
    """
    Real-time risk prediction system with temporal features
    """
    
    def __init__(self, model_path='./models/delinquency_model_advanced.pkl',
                 feature_names_path='./models/feature_names_advanced.json'):
        """Load trained model"""
        print("[INFO] Loading advanced trained model...")
        
        self.model = joblib.load(model_path)
        
        with open(feature_names_path, 'r') as f:
            self.feature_names = json.load(f)
        
        print(f"   [OK] Model loaded successfully")
        print(f"   [OK] Features required: {len(self.feature_names)}")
    
    def predict_single(self, customer_data):
        """
        Predict risk for a single customer with temporal features
        
        Parameters:
        - customer_data: dict with all required features
        
        Returns:
        - result: dict with risk score, level, and recommendations
        """
        
        # Validate features
        missing_features = set(self.feature_names) - set(customer_data.keys())
        if missing_features:
            print(f"[WARN] Warning: Missing features: {missing_features}")
            # Fill missing with 0 (better: use median from training)
            for feature in missing_features:
                customer_data[feature] = 0
        
        # Convert to DataFrame with correct feature order
        df = pd.DataFrame([customer_data])[self.feature_names]
        
        # Make prediction
        risk_score = self.model.predict_proba(df)[:, 1][0]
        risk_class = self.model.predict(df)[0]
        
        # Get feature importance for this prediction
        feature_values = df.iloc[0]
        top_features = self._get_top_contributing_features(feature_values)
        
        # Generate result
        result = {
            'customer_id': customer_data.get('customer_id', 'Unknown'),
            'timestamp': datetime.now().isoformat(),
            'risk_score': float(risk_score),
            'risk_probability_pct': float(risk_score * 100),
            'risk_level': self._classify_risk(risk_score),
            'risk_category': self._get_detailed_category(risk_score),
            'will_default': bool(risk_class),
            'confidence': self._assess_confidence(risk_score),
            'top_contributing_features': top_features,
            'recommended_action': self._get_recommendation(risk_score),
            'intervention_urgency': self._get_urgency_level(risk_score),
            'contact_timeline': self._get_contact_timeline(risk_score)
        }
        
        return result
    
    def predict_batch(self, customers_df):
        """
        Predict risk for multiple customers
        
        Parameters:
        - customers_df: DataFrame with customer data
        
        Returns:
        - results: DataFrame with predictions
        """
        
        print(f"\n[INFO] Processing {len(customers_df)} customers...")
        
        # Ensure all features present
        for feature in self.feature_names:
            if feature not in customers_df.columns:
                customers_df[feature] = 0
        
        # Extract features in correct order
        X = customers_df[self.feature_names]
        
        # Make predictions
        risk_scores = self.model.predict_proba(X)[:, 1]
        risk_classes = self.model.predict(X)
        
        # Create results DataFrame
        results = customers_df.copy()
        results['risk_score'] = risk_scores
        results['risk_level'] = [self._classify_risk(s) for s in risk_scores]
        results['risk_category'] = [self._get_detailed_category(s) for s in risk_scores]
        results['will_default'] = risk_classes
        results['recommended_action'] = [self._get_recommendation(s) for s in risk_scores]
        results['intervention_urgency'] = [self._get_urgency_level(s) for s in risk_scores]
        
        # Summary statistics
        print(f"   [OK] Predictions completed")
        print(f"\n   Risk Distribution:")
        risk_summary = results.groupby('risk_level').size()
        for level, count in risk_summary.items():
            pct = count / len(results) * 100
            print(f"      {level}: {count} ({pct:.1f}%)")
        
        print(f"\n   [URGENT] Urgent Interventions Required:")
        urgent = results[results['intervention_urgency'] == 'URGENT']
        print(f"      {len(urgent)} customers need immediate attention")
        
        return results
    
    def _get_top_contributing_features(self, feature_values, top_n=5):
        """Identify top contributing features for this prediction"""
        # Get feature importance from model
        importances = self.model.feature_importances_
        
        # Weight by actual values
        contributions = []
        for i, (feature, value) in enumerate(feature_values.items()):
            contribution = abs(value * importances[i])
            contributions.append({
                'feature': feature,
                'value': float(value),
                'importance': float(importances[i]),
                'contribution': float(contribution)
            })
        
        # Sort by contribution
        contributions = sorted(contributions, key=lambda x: x['contribution'], reverse=True)
        
        return contributions[:top_n]
    
    def _classify_risk(self, risk_score):
        """Classify risk score into levels"""
        if risk_score >= 0.75:
            return "High"
        elif risk_score >= 0.50:
            return "Medium"
        elif risk_score >= 0.25:
            return "Low"
        else:
            return "Very Low"
    
    def _get_detailed_category(self, risk_score):
        """More granular risk categorization"""
        if risk_score >= 0.85:
            return "Critical - Immediate Default Risk"
        elif risk_score >= 0.75:
            return "High - Urgent Attention Required"
        elif risk_score >= 0.60:
            return "Elevated - Early Warning Signs"
        elif risk_score >= 0.40:
            return "Moderate - Watch List"
        elif risk_score >= 0.25:
            return "Low - Routine Monitoring"
        else:
            return "Very Low - Healthy"
    
    def _assess_confidence(self, risk_score):
        """Assess prediction confidence"""
        # Confidence is higher when score is far from decision boundary (0.5)
        distance_from_boundary = abs(risk_score - 0.5)
        
        if distance_from_boundary > 0.35:
            return "Very High"
        elif distance_from_boundary > 0.25:
            return "High"
        elif distance_from_boundary > 0.15:
            return "Medium"
        else:
            return "Low"
    
    def _get_recommendation(self, risk_score):
        """Get intervention recommendation based on risk"""
        if risk_score >= 0.85:
            return "Emergency Intervention - Offer immediate payment holiday & restructuring"
        elif risk_score >= 0.75:
            return "Urgent Outreach - Offer flexible payment options"
        elif risk_score >= 0.60:
            return "Proactive Contact - Discuss financial health & support"
        elif risk_score >= 0.40:
            return "Wellness Check - Send resources & monitoring"
        elif risk_score >= 0.25:
            return "Routine Follow-up - Maintain engagement"
        else:
            return "No Action Required - Healthy Account"
    
    def _get_urgency_level(self, risk_score):
        """Determine urgency of intervention"""
        if risk_score >= 0.75:
            return "URGENT"
        elif risk_score >= 0.50:
            return "HIGH"
        elif risk_score >= 0.25:
            return "MEDIUM"
        else:
            return "LOW"
    
    def _get_contact_timeline(self, risk_score):
        """Recommended timeline for customer contact"""
        if risk_score >= 0.85:
            return "Immediate (within 24 hours)"
        elif risk_score >= 0.75:
            return "Urgent (within 48 hours)"
        elif risk_score >= 0.60:
            return "High Priority (within 1 week)"
        elif risk_score >= 0.40:
            return "Standard (within 2 weeks)"
        else:
            return "Routine schedule"
    
    def print_prediction_report(self, result):
        """Pretty print prediction result with all details"""
        
        print("\n" + "="*80)
        print("COMPREHENSIVE RISK PREDICTION REPORT")
        print("="*80)
        
        print(f"\n[INFO] Customer ID: {result['customer_id']}")
        print(f"[TIME] Timestamp: {result['timestamp']}")
        
        print(f"\nRISK ASSESSMENT:")
        print(f"   Risk Score: {result['risk_score']:.4f} ({result['risk_probability_pct']:.2f}%)")
        print(f"   Risk Level: {result['risk_level']}")
        print(f"   Category: {result['risk_category']}")
        print(f"   Default Prediction: {'[YES]' if result['will_default'] else '[NO]'}")
        print(f"   Confidence: {result['confidence']}")
        
        print(f"\nTOP CONTRIBUTING FEATURES:")
        for i, feature in enumerate(result['top_contributing_features'], 1):
            print(f"   {i}. {feature['feature']}")
            print(f"      Value: {feature['value']:.4f} | Importance: {feature['importance']:.4f}")
        
        print(f"\nINTERVENTION STRATEGY:")
        print(f"   Urgency: {result['intervention_urgency']}")
        print(f"   Timeline: {result['contact_timeline']}")
        print(f"   Recommended Action:")
        print(f"      {result['recommended_action']}")
        
        print("\n" + "="*80)
    
    def generate_alert_message(self, result):
        """Generate human-friendly alert message for customer outreach"""
        
        risk_score = result['risk_score']
        urgency = result['intervention_urgency']
        
        if urgency == "URGENT":
            greeting = "We're reaching out because we care about your financial wellbeing."
            concern = "Our system has detected some patterns that suggest you might be facing financial pressure."
            offer = "We'd like to offer immediate support options including payment flexibility, EMI restructuring, or a short-term payment holiday."
            action = "Please contact us at [phone] or reply YES to connect with a dedicated support specialist."
        
        elif urgency == "HIGH":
            greeting = "We're here to help with your financial health."
            concern = "We've noticed some changes in your account activity that we'd like to discuss with you."
            offer = "We have several support programs available that might help, including flexible payment options and financial counseling."
            action = "Please reach out at your convenience so we can explore options together."
        
        elif urgency == "MEDIUM":
            greeting = "Your financial wellness matters to us."
            concern = "We want to ensure you're aware of all the resources available to support your financial goals."
            offer = "We're here with budgeting tools, financial planning resources, and support whenever you need it."
            action = "Feel free to reach out if you'd like to discuss any aspect of your finances."
        
        else:
            return "No outreach message needed - account in good standing."
        
        message = f"""{greeting}

{concern}

{offer}

{action}

Remember, seeking help early is a sign of financial wisdom, not weakness. We're here to support you.

Best regards,
Your Banking Partner"""
        
        return message


def example_advanced_prediction():
    """Comprehensive examples showing advanced prediction capabilities"""
    
    print("="*80)
    print("[INFO] ADVANCED RISK PREDICTION EXAMPLES")
    print("="*80)
    
    # Initialize predictor
    predictor = AdvancedRiskPredictor()
    
    # Load feature names to build proper examples
    with open('./models/feature_names_advanced.json', 'r') as f:
        feature_names = json.load(f)
    
    # Example 1: Critical Risk Customer
    print("\n[EXAMPLE 1] Critical Risk Customer (Immediate Default Likely)")
    
    critical_risk = {feature: 0 for feature in feature_names}
    critical_risk.update({
        'current_income': 45000,
        'salary_delay_days': 12,
        'income_variance_6m': 0.35,
        'income_drop_pct': 0.15,
        'current_balance': 3000,
        'balance_change_pct': -0.30,
        'savings_drawdown_ratio': 0.75,
        'liquidity_buffer_ratio': 0.4,
        'credit_limit': 100000,
        'credit_used': 92000,
        'credit_utilization': 0.92,
        'credit_utilization_trend': 0.15,
        'min_payment_only_streak': 3,
        'failed_autodebit_count': 4,
        'discretionary_spend_change_pct': -0.40,
        'essential_spend_increase_pct': 0.20,
        'atm_withdrawal_spike_pct': 1.50,
        'lending_app_payment_count': 8,
        'financial_stress_score': 0.85,
        'cashflow_health': -0.15,
        'emi_to_income_ratio': 0.35
    })
    
    result = predictor.predict_single(critical_risk)
    predictor.print_prediction_report(result)
    
    print("\n[INFO] Suggested Outreach Message:")
    print("-" * 80)
    print(predictor.generate_alert_message(result))
    print("-" * 80)
    
    # Example 2: Healthy Customer
    print("\n\n[EXAMPLE 2] Healthy Customer (Low Risk)")
    
    healthy_customer = {feature: 0 for feature in feature_names}
    healthy_customer.update({
        'current_income': 85000,
        'salary_delay_days': 1,
        'income_variance_6m': 0.05,
        'income_drop_pct': 0.02,
        'current_balance': 45000,
        'balance_change_pct': 0.05,
        'savings_drawdown_ratio': 0.10,
        'liquidity_buffer_ratio': 2.5,
        'credit_limit': 150000,
        'credit_used': 35000,
        'credit_utilization': 0.23,
        'credit_utilization_trend': -0.02,
        'min_payment_only_streak': 0,
        'failed_autodebit_count': 0,
        'discretionary_spend_change_pct': 0.05,
        'essential_spend_increase_pct': 0.02,
        'atm_withdrawal_spike_pct': 0.10,
        'lending_app_payment_count': 0,
        'financial_stress_score': 0.15,
        'cashflow_health': 0.35,
        'emi_to_income_ratio': 0.20
    })
    
    result = predictor.predict_single(healthy_customer)
    predictor.print_prediction_report(result)
    
    print("\n[SUCCESS] Examples completed successfully!")
    print("\nKey Takeaways:")
    print("   • Model provides granular risk assessment")
    print("   • Identifies specific contributing factors")
    print("   • Generates actionable recommendations")
    print("   • Suggests appropriate intervention urgency")
    print("   • Enables personalized customer outreach")


if __name__ == "__main__":
    example_advanced_prediction()
