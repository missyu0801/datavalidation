# Data Validation BDD Test Suite

This directory contains a comprehensive Behavior-Driven Development (BDD) test suite for data validation operations using Cucumber (Behave) framework in Python.

## 🚀 Features
- **Confluence Link**: https://weareadaptive.atlassian.net/wiki/spaces/QAP/pages/5089394689/Data+Testing

- **API Validation**: Test API responses and compare with database data
- **Duplicate Detection**: Identify and handle duplicate records in datasets
- **Data Comparison**: Compare data between different tables and sources
- **Comprehensive Reporting**: Generate detailed test reports in multiple formats (HTML, PDF, JSON)
- **PDF Export**: Download professional PDF reports with interactive charts and complete scenario lists
- **Modular Architecture**: Well-organized step definitions and helper classes
- **Automatic Cleanup**: Output folders are automatically cleared after each test run
- **Python Version Compatibility**: Works with Python 3.8+ (tested on 3.10 and 3.12)

## 🚨 Having Issues?

**Quick Fix for Python Compatibility Issues**: See the [Troubleshooting](#-troubleshooting) section below.


## 🛠️ Installation

**pre-requisites**:
   - python should already be installed and running follow link below for more details
   ``` 
    https://www.python.org/downloads/
   ```


1. **Update pip (Recommended)**:
   ```bash
   # Update pip to latest version to avoid warnings
   pip install --upgrade pip
   # or on some systems:
   pip3 install --upgrade pip
   ```

2. **Install Python Dependencies** (Choose one method):

   **Method A: Compatible Setup (Recommended)**
   ```bash
   python setup_compatible.py
   ```

   **Method B: Standard Installation**
   ```bash
   pip install -r requirements.txt
   ```

3. **Verify Installation**:
   ```bash
   behave --version
   ```

## 🏃‍♂️ Running Tests

> **💡 Quick Start:** Run `python run_tests.py --html-report` then `open reports/html/test_report.html` to see results!

### 📋 Step-by-Step Guide

#### **Step 1: Navigate to the Test Directory**
⚠️ **IMPORTANT**: You must be in the `datavalidation/bdd_tests` directory before running any commands!

```bash
cd /path/to/QA-Sandbox/datavalidation/bdd_tests
```

**Verify you're in the correct directory:**
```bash
pwd
# Should show: /path/to/QA-Sandbox/datavalidation/bdd_tests

ls -la
# Should show: run_tests.py, features/, steps/, etc.
```

#### **Step 2: Run Tests and Generate Reports**
```bash
# Option A: Run all tests with HTML report (RECOMMENDED)
python run_tests.py --html-report

# Option B: Run all tests without reports
python run_tests.py

# Option C: Run specific feature
python run_tests.py --feature api_validation.feature
python run_tests.py --feature duplicate_validation.feature
python run_tests.py --feature data_comparison.feature

# Option D: Run specific feature with HTML report
python run_tests.py --feature api_validation.feature --html-report
python run_tests.py --feature duplicate_validation.feature --html-report
python run_tests.py --feature data_comparison.feature --html-report

# Open the HTML report in your browser (after running with --html-report)
open reports/html/test_report.html
```

#### **Step 3: Check Generated Reports**
After running tests, check these locations:

**📁 Output Files (CSV Data):**
```bash
ls -la data_files/output/
```
- `api-to-csv.csv` - API data converted to CSV
- `duplicates.csv` - Duplicate records found
- `matching_data.csv` - Data comparison results
- `unmatched_data.csv` - Unmatched data analysis

**📊 HTML Report:**
```bash
ls -la reports/html/
```
- `test_report.html` - Visual test report (open in browser)

**📄 PDF Report:**
- **Generate PDF**: Click the "📄 Download PDF" button in the HTML report
- **Features**: 
  - Interactive pie chart showing test results distribution
  - Complete list of all test scenarios organized by feature
  - Generated output files with content preview
- **File naming**: `Data_Validation_BDD_Test_Report_YYYYMMDD_HHMMSS.pdf`

**📄 JSON Report:**
```bash
python run_tests.py --format json --output reports
ls -la reports/
```
- `test_results.json` - Machine-readable test results

#### **Step 4: View Reports**

**🌐 Open HTML Report:**
```bash
# On macOS
open reports/html/test_report.html

# On Linux
xdg-open reports/html/test_report.html

# On Windows
start reports/html/test_report.html
```

**📄 Generate PDF Report:**
1. **Open the HTML report** in your browser (see above)
2. **Click the "📄 Download PDF" button** in the top-right corner
3. **PDF will be automatically downloaded** with filename: `Data_Validation_BDD_Test_Report_YYYYMMDD_HHMMSS.pdf`

**PDF Features:**
- ✅ **Interactive pie chart** showing test results distribution
- ✅ **Complete scenario list** organized by feature
- ✅ **Output file contents** with data preview
- ✅ **Professional formatting** with proper page breaks
- ✅ **No content cutoff** - sections stay together on pages
- ✅ **Timestamped filename** for easy organization

> **💡 Note:** The HTML report will show which feature was run and display accurate statistics based on the actual scenarios executed. When running a specific feature, the report will indicate "Feature Run: [feature_name]" and show only the scenarios from that feature.

**📊 View CSV Data:**
```bash
# View API data
head -5 data_files/output/api-to-csv.csv

# View duplicate analysis
cat data_files/output/duplicates.csv

# View data comparison results
head -5 data_files/output/matching_data.csv
```

### 🚀 Quick Commands Reference

```bash
# Run all tests with HTML report
python run_tests.py --html-report

# Open the HTML report in browser
open reports/html/test_report.html

# Generate PDF from HTML report
# 1. Open the HTML report in browser
# 2. Click the "📄 Download PDF" button
# 3. PDF will be downloaded with timestamped filename

# Run all tests with verbose output
python run_tests.py --verbose

# Run specific feature
python run_tests.py --feature api_validation.feature
python run_tests.py --feature duplicate_validation.feature
python run_tests.py --feature data_comparison.feature

# Run specific feature with HTML report
python run_tests.py --feature api_validation.feature --html-report
python run_tests.py --feature duplicate_validation.feature --html-report
python run_tests.py --feature data_comparison.feature --html-report

# Generate JSON report
python run_tests.py --format json --output reports

# Interactive mode
python run_tests.py --interactive
```


### Using Behave Directly

```bash
# Run all features
behave

# Run specific feature
behave features/api_validation.feature


# Run with HTML output (behave doesn't support --outdir)
behave --format html
```



## 🐛 Troubleshooting

### Common Issues

1. **Module Import Errors**:
   ```bash
   # Ensure you're in the correct directory
   cd /path/to/datavalidation/bdd_tests
   
   # Install dependencies
   pip install -r requirements.txt
   ```

2. **"Command not found" or "No such file or directory"**:
   ```bash
   # Make sure you're in the right directory
   pwd
   # Should show: /path/to/QA-Sandbox/datavalidation/bdd_tests
   
   # If not, navigate there first
   cd /path/to/QA-Sandbox/datavalidation/bdd_tests
   ```

3. **File Not Found Errors**:
   - Ensure `data_files/files/` directory exists
   - Check that required CSV files are present
   - Verify file paths in step definitions

4. **Data Format Issues**:
   - Check CSV file encoding (UTF-8 recommended)
   - Verify column names match expected format
   - Ensure date formats are consistent

5. **pip Warning Messages**:
   ```bash
   # If you see: [notice] A new release of pip is available: 24.2 -> 25.2
   # Simply update pip to the latest version:
   pip install --upgrade pip
   # or on some systems:
   pip3 install --upgrade pip
   ```

### Debug Mode
```bash
# Run with debug output
behave --verbose --no-capture

# Run specific scenario
behave features/api_validation.feature
```

## 🤝 Contributing

1. Follow the existing code structure
2. Add appropriate test coverage
3. Update documentation
4. Run tests before submitting changes

## 🔧 Troubleshooting

### 🚨 Quick Fix for Python Compatibility Issues

**The Problem**: You're getting this error:
```
ValueError: numpy.dtype size changed, may indicate binary incompatibility. Expected 96 from C header, got 88 from PyObject
```

This happens when there's a version mismatch between numpy and pandas, especially across different Python versions.

#### 🚀 Quick Solution (Choose One)

**Option 1: Automatic Fix (Recommended)**
```bash
python setup_compatible.py
```

**Option 2: Manual Fix**
```bash
# Clear everything and reinstall
pip cache purge
pip uninstall pandas numpy behave -y
pip install numpy>=1.21.0,<2.0.0
pip install pandas>=1.5.0,<3.0.0
pip install -r requirements.txt
```

**Option 3: Nuclear Option**
```bash
pip install --force-reinstall --no-cache-dir -r requirements.txt
```

#### ✅ Verify It Works
```bash
python test_setup.py
```

#### 🏃‍♂️ Run Tests
```bash
python run_tests.py
```

### Common Issues

1. **ModuleNotFoundError**: Run `pip install -r requirements.txt`
2. **Permission Errors**: Use `pip install --user -r requirements.txt`
3. **Virtual Environment Issues**: Ensure you're in the correct virtual environment
4. **Multiple Python Versions**: Use `python3` instead of `python` if needed

### 📞 Still Having Issues?

1. **Check Python version**: `python --version` (should be 3.8+)
2. **Check virtual environment**: Make sure you're in the right environment
3. **Try different Python**: Use `python3` instead of `python`
4. **Check permissions**: Use `pip install --user` if needed

### 📄 Get Help

Run this to create a debug file:
```bash
python setup_compatible.py
```
This creates `environment_info.txt` with your system details.

---
*This framework was developed with Python 3.10 but should work with Python 3.8+*

## 📝 Best Practices

1. **Feature Files**: Use clear, descriptive scenario names
2. **Step Definitions**: Keep steps focused and reusable
3. **Helper Classes**: Separate business logic from test code
4. **Data Management**: Use consistent data file naming
5. **Error Handling**: Implement proper exception handling
6. **Documentation**: Keep README and comments up to date

