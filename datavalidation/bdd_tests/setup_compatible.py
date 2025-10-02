#!/usr/bin/env python3
"""
Compatible setup script for Data Validation BDD Framework
Handles Python version compatibility and dependency conflicts
"""

import sys
import subprocess
import os
import platform
from pathlib import Path

def get_python_version():
    """Get Python version information"""
    version = sys.version_info
    return f"{version.major}.{version.minor}.{version.micro}"

def check_python_compatibility():
    """Check if Python version is compatible"""
    version = sys.version_info
    if version.major < 3 or (version.major == 3 and version.minor < 8):
        print("❌ Python 3.8 or higher is required")
        print(f"   Current version: {get_python_version()}")
        return False
    
    print(f"✅ Python version {get_python_version()} is compatible")
    return True

def clear_pip_cache():
    """Clear pip cache to avoid conflicts"""
    try:
        print("🧹 Clearing pip cache...")
        subprocess.run([sys.executable, "-m", "pip", "cache", "purge"], 
                      check=False, capture_output=True)
        print("✅ Pip cache cleared")
    except Exception as e:
        print(f"⚠️  Warning: Could not clear pip cache: {e}")

def uninstall_conflicting_packages():
    """Uninstall potentially conflicting packages"""
    conflicting_packages = ['pandas', 'numpy', 'behave']
    
    for package in conflicting_packages:
        try:
            print(f"🔄 Uninstalling {package}...")
            subprocess.run([sys.executable, "-m", "pip", "uninstall", package, "-y"], 
                          check=False, capture_output=True)
        except Exception as e:
            print(f"⚠️  Warning: Could not uninstall {package}: {e}")

def install_requirements():
    """Install requirements with compatibility handling"""
    try:
        print("📦 Installing requirements...")
        
        # First install numpy with specific version for compatibility
        print("   Installing numpy...")
        subprocess.run([sys.executable, "-m", "pip", "install", "numpy>=1.21.0,<2.0.0"], 
                      check=True)
        
        # Then install pandas
        print("   Installing pandas...")
        subprocess.run([sys.executable, "-m", "pip", "install", "pandas>=1.5.0,<3.0.0"], 
                      check=True)
        
        # Install other requirements
        print("   Installing other requirements...")
        subprocess.run([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"], 
                      check=True)
        
        print("✅ All requirements installed successfully")
        return True
        
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to install requirements: {e}")
        return False

def verify_installation():
    """Verify that all packages are installed correctly"""
    try:
        print("🔍 Verifying installation...")
        
        # Test imports
        import behave
        import pandas as pd
        import numpy as np
        import requests
        
        print(f"   ✅ behave {behave.__version__}")
        print(f"   ✅ pandas {pd.__version__}")
        print(f"   ✅ numpy {np.__version__}")
        print(f"   ✅ requests {requests.__version__}")
        
        # Test basic functionality
        df = pd.DataFrame({'test': [1, 2, 3]})
        assert len(df) == 3, "Pandas basic functionality test failed"
        
        print("✅ All packages working correctly")
        return True
        
    except Exception as e:
        print(f"❌ Verification failed: {e}")
        return False

def create_environment_info():
    """Create environment info file for debugging"""
    info = f"""
Environment Information
======================
Python Version: {get_python_version()}
Platform: {platform.platform()}
Architecture: {platform.architecture()}
Python Executable: {sys.executable}

Installed Packages:
"""
    
    try:
        result = subprocess.run([sys.executable, "-m", "pip", "list"], 
                              capture_output=True, text=True, check=True)
        info += result.stdout
    except Exception as e:
        info += f"Error getting package list: {e}"
    
    with open("environment_info.txt", "w") as f:
        f.write(info)
    
    print("📄 Environment info saved to environment_info.txt")

def main():
    """Main setup function"""
    print("🚀 Data Validation BDD Framework - Compatible Setup")
    print("=" * 60)
    
    # Check Python compatibility
    if not check_python_compatibility():
        sys.exit(1)
    
    # Clear cache and uninstall conflicting packages
    clear_pip_cache()
    uninstall_conflicting_packages()
    
    # Install requirements
    if not install_requirements():
        print("\n💡 Troubleshooting tips:")
        print("   1. Try: pip install --upgrade pip")
        print("   2. Try: pip install --no-cache-dir -r requirements.txt")
        print("   3. Try: pip install --force-reinstall -r requirements.txt")
        print("   4. Check if you have multiple Python versions installed")
        sys.exit(1)
    
    # Verify installation
    if not verify_installation():
        print("\n💡 If verification fails:")
        print("   1. Restart your terminal/IDE")
        print("   2. Check for virtual environment conflicts")
        print("   3. Try running: python -c 'import pandas; print(pandas.__version__)'")
        sys.exit(1)
    
    # Create environment info
    create_environment_info()
    
    print("\n🎉 Setup completed successfully!")
    print("   You can now run: python run_tests.py")

if __name__ == "__main__":
    main()
