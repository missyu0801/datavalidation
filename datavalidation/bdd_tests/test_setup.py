#!/usr/bin/env python3
"""
Test script to verify the BDD framework setup
"""

import sys
import os

def test_imports():
    """Test that all required modules can be imported"""
    print("🔍 Testing imports...")
    
    try:
        import behave
        print(f"   ✅ behave {behave.__version__}")
    except ImportError as e:
        print(f"   ❌ behave import failed: {e}")
        return False
    
    try:
        import pandas as pd
        print(f"   ✅ pandas {pd.__version__}")
    except ImportError as e:
        print(f"   ❌ pandas import failed: {e}")
        return False
    
    try:
        import numpy as np
        print(f"   ✅ numpy {np.__version__}")
    except ImportError as e:
        print(f"   ❌ numpy import failed: {e}")
        return False
    
    try:
        import requests
        print(f"   ✅ requests {requests.__version__}")
    except ImportError as e:
        print(f"   ❌ requests import failed: {e}")
        return False
    
    return True

def test_basic_functionality():
    """Test basic functionality of imported modules"""
    print("🧪 Testing basic functionality...")
    
    try:
        import pandas as pd
        import numpy as np
        
        # Test pandas
        df = pd.DataFrame({'test': [1, 2, 3], 'values': [10, 20, 30]})
        assert len(df) == 3, "Pandas DataFrame creation failed"
        print("   ✅ Pandas DataFrame operations work")
        
        # Test numpy
        arr = np.array([1, 2, 3, 4, 5])
        assert arr.sum() == 15, "Numpy array operations failed"
        print("   ✅ Numpy array operations work")
        
        # Test pandas with numpy
        df['sum'] = df['test'] + df['values']
        assert df['sum'].iloc[0] == 11, "Pandas-Numpy integration failed"
        print("   ✅ Pandas-Numpy integration works")
        
        return True
        
    except Exception as e:
        print(f"   ❌ Basic functionality test failed: {e}")
        return False

def test_behave_setup():
    """Test that behave can find the step definitions"""
    print("🎭 Testing behave setup...")
    
    try:
        # Check if step files exist
        step_files = [
            'steps/api_validation_steps.py',
            'steps/duplicate_validation_steps.py',
            'steps/data_comparison_steps.py'
        ]
        
        for step_file in step_files:
            if not os.path.exists(step_file):
                print(f"   ❌ Missing step file: {step_file}")
                return False
            print(f"   ✅ Found {step_file}")
        
        # Check if feature files exist
        feature_files = [
            'features/api_validation.feature',
            'features/duplicate_validation.feature',
            'features/data_comparison.feature'
        ]
        
        for feature_file in feature_files:
            if not os.path.exists(feature_file):
                print(f"   ❌ Missing feature file: {feature_file}")
                return False
            print(f"   ✅ Found {feature_file}")
        
        return True
        
    except Exception as e:
        print(f"   ❌ Behave setup test failed: {e}")
        return False

def main():
    """Main test function"""
    print("🚀 BDD Framework Setup Test")
    print("=" * 40)
    
    all_tests_passed = True
    
    # Test imports
    if not test_imports():
        all_tests_passed = False
    
    print()
    
    # Test basic functionality
    if not test_basic_functionality():
        all_tests_passed = False
    
    print()
    
    # Test behave setup
    if not test_behave_setup():
        all_tests_passed = False
    
    print()
    print("=" * 40)
    
    if all_tests_passed:
        print("🎉 All tests passed! The BDD framework is ready to use.")
        print("   You can now run: python run_tests.py")
        return 0
    else:
        print("❌ Some tests failed. Please check the errors above.")
        print("   Try running: python setup_compatible.py")
        return 1

if __name__ == "__main__":
    sys.exit(main())
