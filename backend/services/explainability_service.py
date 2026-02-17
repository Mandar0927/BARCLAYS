"""
Explainability Service
SHAP-based model explainability for feature importance
"""

import shap
import pandas as pd
import numpy as np
from typing import List, Dict
from model_registry import model_registry

class ExplainabilityService:
    """
    SHAP explainability service for delinquency model
    """
    
    def __init__(self):
        self.explainer = None
        self.initialized_model = None
        self.feature_names = None
        
    def initialize_explainer(self, model=None, feature_names=None, force=False):
        """Initialize SHAP explainer with loaded model"""
        if model is None:
            model = model_registry.get_delinquency_model()
        
        # Use provided feature_names or fallback to registry
        if feature_names is None:
            feature_names = model_registry.get_feature_names()
            
        # Skip if already initialized with this model (identity check)
        if not force and self.explainer is not None and self.initialized_model is model:
            return
            
        # Store for retrieval during inference
        self.feature_names = feature_names
            
        # Extract target_model if it's a pipeline
        target_model = model
        if hasattr(model, 'named_steps') and 'model' in model.named_steps:
            target_model = model.named_steps['model']
        elif hasattr(model, 'steps') and len(model.steps) > 0:
            target_model = model.steps[-1][1]
            
        if target_model and (hasattr(target_model, 'feature_importances_') or hasattr(target_model, 'coef_')):
            try:
                # Use KernelExplainer for non-tree models if necessary, 
                # but stick to TreeExplainer as it's common in this repo
                self.explainer = shap.TreeExplainer(target_model)
                self.initialized_model = model
                print(f"[OK] SHAP TreeExplainer initialized for {type(target_model).__name__}")
            except Exception as e:
                print(f"[WARN] TreeExplainer failed, trying generic Explainer: {e}")
                try:
                    # Fallback for generic models
                    self.explainer = shap.Explainer(target_model)
                    self.initialized_model = model
                except:
                    print(f"[ERROR] SHAP initialization failed entirely")
                    self.explainer = None
        else:
            print("[WARN] Model not compatible with SHAP")
            
    def get_top_features(self, X: pd.DataFrame, top_n: int = 5) -> List[Dict[str, float]]:
        """
        Get top N contributing features using SHAP values
        """
        if self.explainer is None:
            return self.get_feature_importances_fallback(top_n)
            
        try:
            # Use stored feature names or fallback to registry
            feature_names = self.feature_names
            if not feature_names:
                from model_registry import model_registry
                feature_names = model_registry.get_feature_names()
            
            # Align features for SHAP (critical for XGBoost)
            if feature_names:
                for f in feature_names:
                    if f not in X.columns:
                        X[f] = 0.0
                X = X[feature_names]
            
            # SHAP expects just the values for some explainers
            shap_output = self.explainer(X)
            
            # Handle different SHAP output formats
            if hasattr(shap_output, 'values'):
                shap_values = shap_output.values
            else:
                shap_values = shap_output
                
            # For binary classification (XGB/RF), we might get [N, M, 2] or [N, M]
            if len(shap_values.shape) == 3:
                shap_values = shap_values[:, :, 1] # Positive class
            
            # Get values for first (and only) sample
            sample_shap = shap_values[0]
            feature_names = X.columns.tolist()
            
            feature_importance = []
            for name, val in zip(feature_names, sample_shap):
                # SHAP values can be nested arrays [val] or numpy types
                try:
                    if hasattr(val, 'item'): # numpy scalar
                        impact_val = float(val.item())
                    elif isinstance(val, (list, np.ndarray)) and len(val) > 0:
                        impact_val = float(val[0])
                    else:
                        impact_val = float(val)
                except:
                    impact_val = 0.0
                    
                feature_importance.append({
                    "feature": name,
                    "importance": impact_val
                })
            
            # Sort by absolute impact
            feature_importance.sort(key=lambda x: abs(x['importance']), reverse=True)
            return feature_importance[:top_n]
            
        except Exception as e:
            print(f"[WARN] SHAP failed: {e}")
            import traceback
            traceback.print_exc()
            return self.get_feature_importances_fallback(top_n)
            
    def get_feature_importances_fallback(self, top_n: int = 5) -> List[Dict[str, float]]:
        """Fallback to basic importances"""
        from model_registry import model_registry as registry
        model = registry.get_delinquency_model()
        feature_names = registry.get_feature_names()
        
        if model and hasattr(model, 'feature_importances_') and feature_names:
            importances = model.feature_importances_
            feature_importance = []
            for name, imp in zip(feature_names, importances):
                val = float(imp)
                feature_importance.append({
                    "feature": name, 
                    "importance": val
                })
            feature_importance.sort(key=lambda x: abs(x['importance']), reverse=True)
            return feature_importance[:top_n]
        return []

# Global service instance
_explainability_service = None

def get_explainability_service():
    """Get singleton explainability service"""
    global _explainability_service
    if _explainability_service is None:
        _explainability_service = ExplainabilityService()
    return _explainability_service
