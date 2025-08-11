#!/usr/bin/env python3
"""
Simple test script to verify FRED Macro Dashboard MVP system components.

This script tests that all modules can be imported and initialized without errors.
Run this before using the main dashboard to ensure everything is set up correctly.
"""

import sys
import os

def test_imports():
    """Test that all required modules can be imported."""
    print("Testing module imports...")
    
    try:
        # Test basic imports
        import pandas as pd
        print("✓ pandas imported successfully")
        
        import numpy as np
        print("✓ numpy imported successfully")
        
        import matplotlib.pyplot as plt
        print("✓ matplotlib imported successfully")
        
        import seaborn as sns
        print("✓ seaborn imported successfully")
        
        # Test FRED API
        try:
            import fredapi
            print("✓ fredapi imported successfully")
        except ImportError:
            print("✗ fredapi not available - install with: pip install fredapi")
        
        # Test Yahoo Finance
        try:
            import yfinance
            print("✓ yfinance imported successfully")
        except ImportError:
            print("✗ yfinance not available - install with: pip install yfinance")
        
        # Test dotenv
        try:
            import dotenv
            print("✓ python-dotenv imported successfully")
        except ImportError:
            print("✗ python-dotenv not available - install with: pip install python-dotenv")
            
    except ImportError as e:
        print(f"✗ Import error: {e}")
        return False
    
    return True

def test_config():
    """Test configuration loading."""
    print("\nTesting configuration...")
    
    try:
        # Add src to path
        sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))
        
        # Test config import
        from config import FRED_SERIES, RECESSION_SERIES, REGIME_THRESHOLDS
        print("✓ Configuration loaded successfully")
        print(f"  - {len(FRED_SERIES)} indicators configured")
        print(f"  - Recession series: {RECESSION_SERIES}")
        print(f"  - Regime thresholds: {REGIME_THRESHOLDS}")
        
        return True
        
    except Exception as e:
        print(f"✗ Configuration error: {e}")
        return False

def test_components():
    """Test component initialization."""
    print("\nTesting component initialization...")
    
    try:
        # Test data fetcher
        from data_fred import FREDDataFetcher
        print("✓ FREDDataFetcher class imported")
        
        # Test transformer
        from transforms import DataTransformer
        print("✓ DataTransformer class imported")
        
        # Test signal generator
        from signals import SignalGenerator
        print("✓ SignalGenerator class imported")
        
        # Test visualizer
        from visuals import MacroVisualizer
        print("✓ MacroVisualizer class imported")
        
        # Test tester
        from testing import MacroDashboardTester
        print("✓ MacroDashboardTester class imported")
        
        # Test evaluator
        from eval import DashboardEvaluator
        print("✓ DashboardEvaluator class imported")
        
        return True
        
    except Exception as e:
        print(f"✗ Component initialization error: {e}")
        return False

def test_environment():
    """Test environment setup."""
    print("\nTesting environment setup...")
    
    # Check Python version
    python_version = sys.version_info
    if python_version.major >= 3 and python_version.minor >= 10:
        print(f"✓ Python version: {python_version.major}.{python_version.minor}.{python_version.micro}")
    else:
        print(f"✗ Python version {python_version.major}.{python_version.minor} - requires 3.10+")
        return False
    
    # Check output directories (relative to root directory)
    base_dir = os.path.dirname(os.path.abspath(__file__))
    output_dirs = [
        os.path.join(base_dir, 'out'),
        os.path.join(base_dir, 'out', 'charts'),
        os.path.join(base_dir, 'out', 'data')
    ]
    for dir_path in output_dirs:
        if not os.path.exists(dir_path):
            try:
                os.makedirs(dir_path, exist_ok=True)
                print(f"✓ Created directory: {dir_path}")
            except Exception as e:
                print(f"✗ Failed to create directory {dir_path}: {e}")
                return False
        else:
            print(f"✓ Directory exists: {dir_path}")
    
    return True

def main():
    """Run all tests."""
    print("="*60)
    print("FRED MACRO DASHBOARD MVP - SYSTEM TEST")
    print("="*60)
    
    tests = [
        ("Module Imports", test_imports),
        ("Configuration", test_config),
        ("Components", test_components),
        ("Environment", test_environment)
    ]
    
    results = []
    for test_name, test_func in tests:
        try:
            result = test_func()
            results.append((test_name, result))
        except Exception as e:
            print(f"✗ {test_name} failed with exception: {e}")
            results.append((test_name, False))
    
    # Summary
    print("\n" + "="*60)
    print("TEST SUMMARY")
    print("="*60)
    
    passed = 0
    total = len(results)
    
    for test_name, result in results:
        status = "PASS" if result else "FAIL"
        print(f"{test_name}: {status}")
        if result:
            passed += 1
    
    print(f"\nOverall: {passed}/{total} tests passed")
    
    if passed == total:
        print("\n🎉 All tests passed! The system is ready to use.")
        print("\nNext steps:")
        print("1. Get your FRED API key from: https://fred.stlouisfed.org/docs/api/api_key.html")
        print("2. Create a .env file with: FRED_API_KEY=your_key_here")
        print("3. Run: python src/main.py")
    else:
        print(f"\n❌ {total - passed} test(s) failed. Please fix the issues above.")
        return 1
    
    return 0

if __name__ == "__main__":
    sys.exit(main()) 