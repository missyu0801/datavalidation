#!/usr/bin/env python3
"""
Verification script to test the BDD setup and ensure all components are working correctly.
"""

import os
import sys
import subprocess
import importlib.util


def check_python_version():
    """Check if Python version is compatible."""
    print("🐍 Checking Python version...")
    version = sys.version_info
    if version.major >= 3 and version.minor >= 7:
        print(f"✅ Python {version.major}.{version.minor}.{version.micro} is compatible")
        return True
    else:
        print(f"❌ Python {version.major}.{version.minor}.{version.micro} is not compatible. Need Python 3.7+")
        return False


def check_dependencies():
    """Check if all required dependencies are installed."""
    print("\n📦 Checking dependencies...")
    
    required_packages = [
        'behave',
        'pandas',
        'requests',
        'pytest'
    ]
    
    missing_packages = []
    
    for package in required_packages:
        try:
            spec = importlib.util.find_spec(package)
            if spec is None:
                missing_packages.append(package)
            else:
                print(f"✅ {package} is installed")
        except ImportError:
            missing_packages.append(package)
    
    if missing_packages:
        print(f"❌ Missing packages: {', '.join(missing_packages)}")
        print("Install them using: pip install -r requirements.txt")
        return False
    else:
        print("✅ All required packages are installed")
        return True


def check_directory_structure():
    """Check if all required directories and files exist."""
    print("\n📁 Checking directory structure...")
    
    required_dirs = [
        'features',
        'steps',
        'data_validation_helpers',
        'data_files/files',
        'data_files/output',
        'reports'
    ]
    
    required_files = [
        'features/api_validation.feature',
        'features/duplicate_validation.feature',
        'features/data_comparison.feature',
        'steps/api_validation_steps.py',
        'steps/duplicate_validation_steps.py',
        'steps/data_comparison_steps.py',
        'data_validation_helpers/api_validator.py',
        'data_validation_helpers/duplicate_checker.py',
        'data_validation_helpers/data_comparator.py',
        'behave.ini',
        'environment.py',
        'run_tests.py',
        'requirements.txt'
    ]
    
    missing_items = []
    
    # Check directories
    for directory in required_dirs:
        if os.path.exists(directory):
            print(f"✅ Directory {directory} exists")
        else:
            print(f"❌ Directory {directory} is missing")
            missing_items.append(directory)
    
    # Check files
    for file_path in required_files:
        if os.path.exists(file_path):
            print(f"✅ File {file_path} exists")
        else:
            print(f"❌ File {file_path} is missing")
            missing_items.append(file_path)
    
    if missing_items:
        print(f"\n❌ Missing items: {len(missing_items)}")
        return False
    else:
        print("\n✅ All required directories and files exist")
        return True


def check_behave_installation():
    """Check if Behave is properly installed and can run."""
    print("\n🧪 Checking Behave installation...")
    
    try:
        result = subprocess.run(['behave', '--version'], 
                              capture_output=True, text=True, timeout=10)
        if result.returncode == 0:
            print(f"✅ Behave is installed: {result.stdout.strip()}")
            return True
        else:
            print(f"❌ Behave command failed: {result.stderr}")
            return False
    except subprocess.TimeoutExpired:
        print("❌ Behave command timed out")
        return False
    except FileNotFoundError:
        print("❌ Behave command not found")
        return False
    except Exception as e:
        print(f"❌ Error checking Behave: {e}")
        return False


def check_test_data():
    """Check if test data files exist."""
    print("\n📊 Checking test data...")
    
    test_data_files = [
        'data_files/files/test1.csv',
        'data_files/files/should_be_added.csv'
    ]
    
    missing_data = []
    
    for file_path in test_data_files:
        if os.path.exists(file_path):
            print(f"✅ Test data file {file_path} exists")
        else:
            print(f"⚠️  Test data file {file_path} is missing (optional)")
            missing_data.append(file_path)
    
    if missing_data:
        print(f"ℹ️  Note: {len(missing_data)} test data files are missing but not required for basic functionality")
    
    return True


def run_dry_run_test():
    """Run a dry run test to verify the setup works."""
    print("\n🏃‍♂️ Running dry run test...")
    
    try:
        # Change to the correct directory
        original_dir = os.getcwd()
        os.chdir(os.path.dirname(os.path.abspath(__file__)))
        
        # Run behave dry run
        result = subprocess.run(['behave', '--dry-run', 'features/'], 
                              capture_output=True, text=True, timeout=30)
        
        if result.returncode == 0:
            print("✅ Dry run test passed - Behave can parse all feature files")
            return True
        else:
            print(f"❌ Dry run test failed: {result.stderr}")
            return False
            
    except subprocess.TimeoutExpired:
        print("❌ Dry run test timed out")
        return False
    except Exception as e:
        print(f"❌ Error running dry run test: {e}")
        return False
    finally:
        os.chdir(original_dir)


def main():
    """Main verification function."""
    print("🔍 Data Validation BDD Setup Verification")
    print("=" * 50)
    
    checks = [
        ("Python Version", check_python_version),
        ("Dependencies", check_dependencies),
        ("Directory Structure", check_directory_structure),
        ("Behave Installation", check_behave_installation),
        ("Test Data", check_test_data),
        ("Dry Run Test", run_dry_run_test)
    ]
    
    passed_checks = 0
    total_checks = len(checks)
    
    for check_name, check_function in checks:
        try:
            if check_function():
                passed_checks += 1
        except Exception as e:
            print(f"❌ Error in {check_name}: {e}")
    
    print("\n" + "=" * 50)
    print(f"Verification Results: {passed_checks}/{total_checks} checks passed")
    
    if passed_checks == total_checks:
        print("🎉 All checks passed! Your BDD setup is ready to use.")
        print("\nNext steps:")
        print("1. Run tests: python run_tests.py")
        print("2. Run specific feature: python run_tests.py --feature api_validation.feature")
        print("3. Interactive mode: python run_tests.py --interactive")
        return True
    else:
        print("⚠️  Some checks failed. Please fix the issues above before running tests.")
        return False


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
