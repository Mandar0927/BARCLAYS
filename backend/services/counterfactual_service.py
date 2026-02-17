"""
Counterfactual Risk Explanation Engine
Uses iterative optimization to find minimum changes needed to reduce risk below threshold.
"""
import pandas as pd
import numpy as np
from typing import Dict, List, Optional
import shap

class CounterfactualService:
    """
    SHAP-based counterfactual explanation engine.
    Answers: "What would it take to get approved?"
    """
    
    def __init__(self, model=None, explainer=None, threshold: float = 0.5):
        """
        Args:
            model: Trained model (pipeline)
            explainer: SHAP explainer instance
            threshold: Risk threshold for approval
        """
        self.model = model
        self.explainer = explainer
        self.threshold = threshold
        
    def generate_counterfactual(
        self, 
        original_features: pd.DataFrame, 
        original_pd: float,
        top_n: int = 3
    ) -> Dict:
        """
        Generate counterfactual recommendations.
        
        Args:
            original_features: Original feature DataFrame
            original_pd: Original PD score
            top_n: Number of top features to adjust
            
        Returns:
            Dictionary with counterfactual suggestions
        """
        if original_pd < self.threshold:
            return {
                "needs_improvement": False,
                "current_pd": float(original_pd),
                "suggestions": []
            }
        
        try:
            # 1. Get SHAP values
            # Crucial: If model is a pipeline, we must transform features first because 
            # explainer is typically explaining the final estimator (XGBoost) which expects transformed features.
            
            X_explained = original_features
            
            if hasattr(self.model, 'steps') or hasattr(self.model, 'named_steps'):
                try:
                    # Assume last step is the model, previous steps are preprocessing
                    # We can use the pipeline to transform, providing it supports it
                    # (StandardScaler, etc do)
                    
                    # Check if we can slice the pipeline (all steps except last)
                    if hasattr(self.model, '__getitem__'):
                        preprocessor = self.model[:-1]
                        X_explained = preprocessor.transform(original_features)
                        
                        # Use feature names from preprocessor if available (e.g. for OneHot)
                        # For now, we reuse original names if 1-to-1 mapping, or generic
                        if hasattr(X_explained, 'columns'):
                             feature_names = X_explained.columns
                        elif hasattr(preprocessor, 'get_feature_names_out'):
                             try:
                                 feature_names = preprocessor.get_feature_names_out()
                             except:
                                 feature_names = original_features.columns # fallback
                        else:
                             feature_names = original_features.columns # fallback risk
                             
                    else:
                        print("[WARN] Model is pipeline but not slicing-compatible. Using raw features for SHAP.")
                except Exception as e:
                    print(f"[WARN] Pipeline transformation for SHAP failed: {e}")
                    # Fallback to raw features
            
            try:
                shap_values = self.explainer.shap_values(X_explained)
            except Exception as shap_err:
                print(f"[ERROR] SHAP values calculation failed: {shap_err}")
                # High-level fallback: if it's a feature count mismatch, try to log exactly what's happening
                if "Check failed" in str(shap_err) or "mismatch" in str(shap_err).lower():
                    print(f"[DEBUG] Feature count mismatch: Explainer expected different shape than {X_explained.shape}")
                raise shap_err

            # Handle different SHAP output formats
            if isinstance(shap_values, list):
                shap_values = shap_values[1]  # Binary classification, take positive class
            
            # Get feature importances
            if len(shap_values.shape) > 1:
                 shap_values_vec = shap_values[0]
            else:
                 shap_values_vec = shap_values

            feature_importance = np.abs(shap_values_vec)
            
            # Use current features from X_explained if it's a DataFrame
            if isinstance(X_explained, pd.DataFrame):
                feature_names = X_explained.columns.tolist()
            else:
                # If it's a numpy array, we need to hope the names provided/guessed match
                if len(feature_names) != len(feature_importance):
                    print(f"[WARN] SHAP feature name mismatch: {len(feature_names)} vs {len(feature_importance)}")
                    feature_names = [f"Feature {i}" for i in range(len(feature_importance))]
            
            # Sort by importance
            top_indices = np.argsort(feature_importance)[::-1][:top_n]
            top_features = [(feature_names[i], shap_values_vec[i], feature_importance[i]) 
                           for i in top_indices]
            
            # 2. Generate suggestions based on SHAP direction
            suggestions = []
            modified_features = original_features.copy()
            
            for feature_name, shap_value, importance in top_features:
                current_value = original_features[feature_name].iloc[0]
                
                # Determine direction to adjust
                if shap_value > 0:  # Feature is increasing risk
                    # Reduce the feature
                    if "utilization" in feature_name.lower():
                        target_value = max(0.0, current_value - 0.15)  # Reduce by 15%
                        suggestion = f"Reduce {feature_name} from {current_value:.2%} to {target_value:.2%}"
                    elif "debt" in feature_name.lower() or "pressure" in feature_name.lower():
                        target_value = current_value * 0.8  # Reduce by 20%
                        suggestion = f"Reduce {feature_name} from {current_value:.2f} to {target_value:.2f}"
                    elif "emi" in feature_name.lower():
                        target_value = current_value * 0.85
                        suggestion = f"Reduce monthly EMI from ₹{current_value:.0f} to ₹{target_value:.0f}"
                    else:
                        target_value = current_value * 0.9
                        suggestion = f"Reduce {feature_name} by 10%"
                    
                    modified_features[feature_name] = target_value
                    
                else:  # Feature is decreasing risk (negative SHAP)
                    # Increase the feature
                    if "savings" in feature_name.lower() or "buffer" in feature_name.lower():
                        target_value = current_value * 1.5  # Increase by 50%
                        suggestion = f"Increase {feature_name} from {current_value:.2f} to {target_value:.2f}"
                    elif "income" in feature_name.lower():
                        target_value = current_value * 1.2
                        suggestion = f"Increase income from ₹{current_value:.0f} to ₹{target_value:.0f}"
                    else:
                        target_value = current_value * 1.3
                        suggestion = f"Increase {feature_name} by 30%"
                    
                    modified_features[feature_name] = target_value
                
                suggestions.append({
                    "feature": feature_name,
                    "current_value": float(current_value),
                    "target_value": float(target_value),
                    "shap_impact": float(shap_value),
                    "recommendation": suggestion
                })
            
            # 3. Recalculate PD with modified features
            counterfactual_pd = self.model.predict_proba(modified_features)[:, 1][0]
            
            return {
                "needs_improvement": True,
                "current_pd": float(original_pd),
                "counterfactual_pd": float(counterfactual_pd),
                "pd_reduction": float(original_pd - counterfactual_pd),
                "threshold": self.threshold,
                "suggestions": suggestions,
                "would_approve": bool(counterfactual_pd < self.threshold)
            }
            
        except Exception as e:
            print(f"[ERROR] Counterfactual generation failed: {e}")
            import traceback
            traceback.print_exc()
            return {
                "needs_improvement": True,
                "current_pd": float(original_pd),
                "error": str(e),
                "suggestions": []
            }
