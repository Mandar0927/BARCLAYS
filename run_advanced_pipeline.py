"""
MASTER EXECUTION SCRIPT - ADVANCED VERSION
Runs the complete production-grade ML pipeline with temporal features
"""

import subprocess
import sys
import os
from datetime import datetime

def print_header(text):
    """Print formatted header"""
    print("\n" + "="*80)
    print(f"  {text}")
    print("="*80 + "\n")

def run_command(command, description):
    """Run a Python script and handle errors"""
    print(f"🚀 {description}...")
    print(f"   Command: python {command}")
    
    try:
        result = subprocess.run(
            [sys.executable, command],
            check=True,
            capture_output=True,
            text=True
        )
        print(result.stdout)
        print(f"✅ {description} completed successfully!\n")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Error in {description}:")
        print(e.stderr)
        return False

def check_dependencies():
    """Check if required packages are installed"""
    print_header("CHECKING DEPENDENCIES")
    
    required_packages = [
        'pandas', 'numpy', 'sklearn', 'xgboost', 
        'matplotlib', 'seaborn', 'shap', 'joblib'
    ]
    
    missing = []
    for package in required_packages:
        try:
            __import__(package)
            print(f"   ✓ {package}")
        except ImportError:
            missing.append(package)
            print(f"   ✗ {package} - NOT INSTALLED")
    
    if missing:
        print(f"\n⚠️  Missing packages: {', '.join(missing)}")
        print("   Run: pip install -r requirements.txt")
        return False
    
    print("\n✅ All dependencies installed!")
    return True

def main():
    """Execute complete advanced ML pipeline"""
    
    start_time = datetime.now()
    
    print_header("PRE-DELINQUENCY INTERVENTION ENGINE")
    print("    ADVANCED ML Training Pipeline with Temporal Features")
    print(f"    Started: {start_time.strftime('%Y-%m-%d %H:%M:%S')}")
    
    # Check dependencies
    if not check_dependencies():
        print("\n❌ Please install dependencies first:")
        print("   pip install -r requirements.txt")
        sys.exit(1)
    
    # Step 1: Generate Temporal Data
    print_header("STEP 1: GENERATE TEMPORAL DATASET")
    print("Creating time-series transaction data with proper temporal structure...")
    if not run_command('generate_temporal_data.py', 'Temporal Data Generation'):
        sys.exit(1)
    
    # Step 2: Train Advanced Model
    print_header("STEP 2: TRAIN ADVANCED ML MODEL")
    print("Training XGBoost with temporal features and time-based splitting...")
    if not run_command('train_model_advanced.py', 'Advanced Model Training'):
        sys.exit(1)
    
    # Step 3: Test Advanced Predictions
    print_header("STEP 3: TEST ADVANCED PREDICTIONS")
    print("Testing real-time risk prediction with temporal features...")
    if not run_command('predict_customer_advanced.py', 'Advanced Prediction Testing'):
        sys.exit(1)
    
    # Step 4: Generate Advanced Explainability
    print_header("STEP 4: GENERATE ADVANCED EXPLAINABILITY")
    print("Creating comprehensive SHAP explanations with risk drivers...")
    if not run_command('model_explainability_advanced.py', 'Advanced SHAP Explainability'):
        sys.exit(1)
    
    # Summary
    end_time = datetime.now()
    duration = (end_time - start_time).total_seconds()
    
    print_header("✅ ADVANCED PIPELINE COMPLETED SUCCESSFULLY!")
    
    print(f"⏱️  Total execution time: {duration:.1f} seconds ({duration/60:.1f} minutes)")
    print(f"📅 Completed: {end_time.strftime('%Y-%m-%d %H:%M:%S')}")
    
    print("\n📁 Generated Files:")
    print("   📊 Data:")
    print("      • banking_temporal_data.csv (temporal transaction records)")
    print("   🤖 Model:")
    print("      • ./models/delinquency_model_advanced.pkl")
    print("      • ./models/feature_names_advanced.json")
    print("      • ./models/model_metadata_advanced.json")
    print("   📈 Visualizations:")
    print("      • ./plots/confusion_matrix.png")
    print("      • ./plots/roc_curve.png")
    print("      • ./plots/feature_importance.png")
    print("      • ./plots/risk_distribution.png")
    print("      • ./plots/precision_recall_curve.png")
    print("      • ./plots/shap_summary_advanced.png")
    print("      • ./plots/shap_bar_advanced.png")
    
    print("\n🎯 Key Features of Advanced Model:")
    print("   ✅ Temporal feature engineering (rolling windows)")
    print("   ✅ Time-based train/test split (no data leakage)")
    print("   ✅ Forward-looking 30-day prediction")
    print("   ✅ Composite financial stress score")
    print("   ✅ Trend analysis (slope calculations)")
    print("   ✅ SHAP explainability with detailed drivers")
    print("   ✅ Risk categorization with intervention urgency")
    print("   ✅ Production-grade architecture")
    
    print("\n🏆 Next Steps:")
    print("   1. Review model performance in ./plots/")
    print("   2. Examine temporal feature patterns")
    print("   3. Study SHAP explanations for risk drivers")
    print("   4. Build FastAPI or Streamlit interface")
    print("   5. Deploy with real-time data pipeline")
    print("   6. Add monitoring and alerting system")
    
    print("\n💡 For Hackathon Presentation:")
    print("   • Emphasize temporal feature engineering")
    print("   • Show time-based validation (no leakage)")
    print("   • Demonstrate SHAP transparency")
    print("   • Highlight 30-day early warning")
    print("   • Explain business impact ($$ saved)")
    
    print("\n🚀 Your production-grade model is ready for deployment!")
    print("="*80 + "\n")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⚠️  Pipeline interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n\n❌ Unexpected error: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
