"""
Risk Stability Score Calculator
Monte Carlo simulation to assess prediction robustness.
"""
import pandas as pd
import numpy as np
from typing import Dict

class StabilityService:
    """
    Calculates risk stability using Monte Carlo simulation.
    Tests how much predictions vary under small input perturbations.
    """
    
    def __init__(self, model=None, n_simulations: int = 10, noise_std: float = 0.05):
        """
        Args:
            model: Trained model pipeline
            n_simulations: Number of Monte Carlo runs
            noise_std: Standard deviation of Gaussian noise (relative to value)
        """
        self.model = model
        self.n_simulations = n_simulations
        self.noise_std = noise_std
    
    def calculate_stability(self, features: pd.DataFrame) -> Dict:
        """
        Calculate stability score via Monte Carlo simulation.
        
        Args:
            features: Original feature DataFrame
            
        Returns:
            Dictionary with stability metrics
        """
        if self.model is None:
            return {
                "stability_score": 0.0,
                "error": "Model not available"
            }
        
        try:
            # Get baseline prediction
            baseline_pd = self.model.predict_proba(features)[:, 1][0]
            
            # Run simulations
            simulated_pds = []
            
            for i in range(self.n_simulations):
                # Add Gaussian noise to features
                noisy_features = features.copy()
                
                for col in features.columns:
                    if features[col].dtype in [np.float64, np.float32, np.int64, np.int32]:
                        original_value = features[col].iloc[0]
                        # Add relative noise (proportional to value)
                        noise = np.random.normal(0, abs(original_value) * self.noise_std)
                        noisy_features[col] = original_value + noise
                        
                        # Clip to reasonable bounds
                        if "utilization" in col.lower():
                            noisy_features[col] = np.clip(noisy_features[col], 0, 1)
                        elif col in ['income', 'savings', 'balance']:
                            noisy_features[col] = np.clip(noisy_features[col], 0, None)
                
                # Predict
                pd_value = self.model.predict_proba(noisy_features)[:, 1][0]
                simulated_pds.append(pd_value)
            
            # Calculate statistics
            simulated_pds = np.array(simulated_pds)
            std_dev = np.std(simulated_pds)
            mean_pd = np.mean(simulated_pds)
            
            # Stability score: 1 - normalized std dev
            # Higher score = more stable
            stability_score = 1.0 - min(std_dev / 0.5, 1.0)  # Normalize by max expected std
            
            # Confidence categories
            if stability_score > 0.8:
                confidence = "VERY_HIGH"
            elif stability_score > 0.6:
                confidence = "HIGH"
            elif stability_score > 0.4:
                confidence = "MEDIUM"
            else:
                confidence = "LOW"
            
            return {
                "stability_score": float(stability_score),
                "confidence_category": confidence,
                "baseline_pd": float(baseline_pd),
                "mean_simulated_pd": float(mean_pd),
                "std_deviation": float(std_dev),
                "min_pd": float(np.min(simulated_pds)),
                "max_pd": float(np.max(simulated_pds)),
                "n_simulations": self.n_simulations
            }
            
        except Exception as e:
            print(f"[ERROR] Stability calculation failed: {e}")
            return {
                "stability_score": 0.0,
                "error": str(e)
            }
