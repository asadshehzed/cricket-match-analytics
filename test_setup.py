"""
Test script to verify project setup
"""

import os
import sys
from pathlib import Path

def test_imports():
    """Test if all required modules can be imported"""
    print("Testing imports...")
    try:
        import pandas as pd
        print("[OK] pandas")
        
        import numpy as np
        print("[OK] numpy")
        
        import sklearn
        print("[OK] scikit-learn")
        
        import xgboost
        print("[OK] xgboost")
        
        import lightgbm
        print("[OK] lightgbm")
        
        import matplotlib
        print("[OK] matplotlib")
        
        import seaborn
        print("[OK] seaborn")
        
        import plotly
        print("[OK] plotly")
        
        import streamlit
        print("[OK] streamlit")
        
        return True
    except ImportError as e:
        print(f"[ERROR] Import error: {e}")
        return False

def test_project_structure():
    """Test if project structure is correct"""
    print("\nTesting project structure...")
    
    required_dirs = [
        "data",
        "features",
        "models",
        "dashboard",
        "notebooks",
        "report"
    ]
    
    all_exist = True
    for dir_name in required_dirs:
        if os.path.exists(dir_name):
            print(f"[OK] {dir_name}/")
        else:
            print(f"[MISSING] {dir_name}/")
            all_exist = False
    
    return all_exist

def test_modules():
    """Test if project modules can be imported"""
    print("\nTesting project modules...")
    
    sys.path.append(str(Path(__file__).parent))
    
    try:
        from features.data_loader import CricketDataLoader
        print("[OK] features.data_loader")
        
        from features.feature_engineering import CricketFeatureEngineer
        print("[OK] features.feature_engineering")
        
        from features.matchup_profiles import MatchupProfiles
        print("[OK] features.matchup_profiles")
        
        from features.pressure_index import PressureIndexCalculator
        print("[OK] features.pressure_index")
        
        return True
    except ImportError as e:
        print(f"[ERROR] Module import error: {e}")
        return False

def test_data_directory():
    """Test if data directory has files"""
    print("\nTesting data directory...")
    
    if not os.path.exists("data"):
        print("[ERROR] data/ directory not found")
        return False
    
    json_files = [f for f in os.listdir("data") if f.endswith(".json")]
    
    if len(json_files) > 0:
        print(f"[OK] Found {len(json_files)} JSON files in data/")
        return True
    else:
        print("[WARNING] No JSON files found in data/ (this is okay if you haven't extracted data yet)")
        return True  # Not a critical error

def main():
    """Run all tests"""
    print("=" * 60)
    print("CRICKET ANALYTICS PROJECT SETUP TEST")
    print("=" * 60)
    
    results = []
    
    results.append(("Dependencies", test_imports()))
    results.append(("Project Structure", test_project_structure()))
    results.append(("Project Modules", test_modules()))
    results.append(("Data Directory", test_data_directory()))
    
    print("\n" + "=" * 60)
    print("TEST RESULTS")
    print("=" * 60)
    
    for test_name, result in results:
        status = "PASS" if result else "FAIL"
        print(f"{test_name}: {status}")
    
    all_passed = all(result for _, result in results)
    
    if all_passed:
        print("\n[SUCCESS] All tests passed! Project setup is complete.")
    else:
        print("\n[FAILURE] Some tests failed. Please check the errors above.")
    
    return all_passed

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)

