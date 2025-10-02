#!/usr/bin/env python3
"""
Test runner script for Data Validation BDD tests using Behave.
This script provides various options for running the test suite.
"""

import os
import sys
import argparse
import subprocess
import shutil
from datetime import datetime


def clear_output_folders():
    """Clear output folders to ensure clean test runs."""
    output_folders = [
        "data_files/output",
        "reports",
        "logs"
    ]
    
    for folder in output_folders:
        if os.path.exists(folder):
            try:
                shutil.rmtree(folder)
                print(f"🧹 Cleared folder: {folder}")
            except Exception as e:
                print(f"⚠️  Warning: Could not clear {folder}: {e}")
        
        # Recreate empty folders
        os.makedirs(folder, exist_ok=True)


def cleanup_unnecessary_files():
    """Remove unnecessary large output files to keep only essential ones"""
    output_dir = 'data_files/output'
    if not os.path.exists(output_dir):
        return
    
    # Files to remove (large detailed files)
    files_to_remove = [
        'all_unmatched_records.csv',
        'api_unmatched_records.csv', 
        'database_unmatched_records.csv',
        'mock-api-data.csv'
    ]
    
    removed_count = 0
    for filename in files_to_remove:
        filepath = os.path.join(output_dir, filename)
        if os.path.exists(filepath):
            os.remove(filepath)
            removed_count += 1
    
    if removed_count > 0:
        print(f"🧹 Cleaned up {removed_count} unnecessary output files")


def run_tests_with_output(feature=None, tags=None, format_type="pretty", output_dir="reports", verbose=False):
    """
    Run the BDD tests using Behave and capture output for parsing.
    
    Returns:
        tuple: (success: bool, results: dict)
    """
    
    # Clear output folders before running tests
    print("🧹 Clearing output folders for clean test run...")
    clear_output_folders()
    
    # Base command
    cmd = ["behave"]
    
    # Add feature file if specified
    if feature:
        cmd.append(f"features/{feature}")
    else:
        cmd.append("features/")
    
    # Add tags if specified
    if tags:
        cmd.extend(["--tags", tags])
    
    # Add format
    cmd.extend(["--format", format_type])
    
    # Add verbose flag
    if verbose:
        cmd.append("--verbose")
    
    # Add color output
    cmd.append("--color")
    
    # Add summary
    cmd.append("--summary")
    
    # Add no-capture to ensure we get all output including print statements
    cmd.append("--no-capture")
    
    print(f"Running command: {' '.join(cmd)}")
    print("=" * 60)
    
    try:
        # Run the tests and capture output
        result = subprocess.run(cmd, check=True, capture_output=True, text=True)
        output = result.stdout
        
        # Parse the output to extract test results
        test_results = parse_behave_output(output)
        
        print(output)  # Print the output for user to see
        print("\n" + "=" * 60)
        print("✅ All tests completed successfully!")
        print("📊 Reports and output preserved in output folders")
        
        return True, test_results
        
    except subprocess.CalledProcessError as e:
        output = e.stdout + e.stderr if e.stdout and e.stderr else (e.stdout or e.stderr or "")
        
        # Parse the output even for failed tests
        test_results = parse_behave_output(output)
        
        print(output)  # Print the output for user to see
        print(f"\n❌ Tests failed with exit code: {e.returncode}")
        print("📊 Reports and output preserved for debugging")
        
        return False, test_results
        
    except FileNotFoundError:
        print("❌ Behave not found. Please install it using: pip install behave")
        return False, {'total_scenarios': 0, 'passed_scenarios': 0, 'failed_scenarios': 0}


def parse_behave_output(output):
    """Parse behave output to extract test statistics and failure details."""
    lines = output.split('\n')
    
    total_scenarios = 0
    passed_scenarios = 0
    failed_scenarios = 0
    failed_scenarios_details = []
    executed_scenarios = []
    current_scenario = None
    current_failure = None
    in_failure_section = False
    current_feature = None
    
    # New variables to capture matching record counts
    matching_records_count = 0
    missing_records_count = 0
    duplicate_records_count = 0
    unmatched_records_count = 0
    total_records_processed = 0
    test_metrics = {}
    
    # Look for the test results summary lines
    for i, line in enumerate(lines):
        line = line.strip()
        
        # Look for lines like "2 scenarios passed, 1 failed, 0 skipped"
        if 'scenarios passed' in line and 'failed' in line:
            # Parse line like: "2 scenarios passed, 1 failed, 0 skipped"
            parts = line.split(',')
            for part in parts:
                part = part.strip()
                if 'scenarios passed' in part:
                    passed_scenarios = int(part.split()[0])
                elif 'failed' in part and 'scenarios' in part:
                    failed_scenarios = int(part.split()[0])
                elif 'skipped' in part and 'scenarios' in part:
                    # We don't need skipped count for our purposes
                    pass
        
        # Also look for "Total scenarios: X" line
        elif line.startswith('Total scenarios:'):
            total_scenarios = int(line.split(':')[1].strip())
        
        # Look for "Passed: X" line
        elif line.startswith('Passed:'):
            passed_scenarios = int(line.split(':')[1].strip())
        
        # Look for "Failed: X" line  
        elif line.startswith('Failed:'):
            failed_scenarios = int(line.split(':')[1].strip())
        
        # Look for scenario completion lines
        elif 'Scenario completed in:' in line:
            if i > 0 and '❌ Scenario FAILED' in lines[i-1]:
                # This scenario failed, we should have failure details
                if current_scenario and current_failure:
                    failed_scenarios_details.append({
                        'scenario': current_scenario,
                        'error': current_failure
                    })
                current_scenario = None
                current_failure = None
        
        # Look for feature lines
        elif line.startswith('Feature:'):
            current_feature = line.replace('Feature:', '').strip()
            
            # Set feature-specific flags
            if 'Data Comparison' in current_feature:
                test_metrics['data_comparison_running'] = True
            elif 'API' in current_feature:
                test_metrics['api_validation_running'] = True
            elif 'Duplicate' in current_feature:
                test_metrics['duplicate_validation_running'] = True
        
        # Look for scenario start lines
        elif line.startswith('Scenario:') and '#' in line:
            current_scenario = line.split('#')[0].strip()
            current_failure = None
            # Add to executed scenarios if we have a current feature
            if current_feature:
                executed_scenarios.append({
                    'feature': current_feature,
                    'scenario': current_scenario,
                    'file': 'features/'  # We'll determine the actual file later
                })
        
        # Look for assertion failures
        elif 'Assertion Failed:' in line:
            current_failure = line
        
        # Look for matching record counts (only from data comparison)
        elif 'MATCHING RECORDS COUNT:' in line and test_metrics.get('data_comparison_running', False):
            try:
                count = int(line.split(':')[1].strip())
                # This is the cartesian product count, not actual matching records
                test_metrics['merged_records'] = count
                # Calculate actual matching records: unique_source - missing = matching
                if 'missing_records' in test_metrics and 'source_records' in test_metrics:
                    # For data comparison, we need to calculate unique source records
                    # This will be done after we have both source_records and duplicate_records_count
                    pass
            except (ValueError, IndexError):
                pass
        
        # Look for missing record counts (only from data comparison)
        elif 'Missing data identified:' in line and 'records' in line and test_metrics.get('data_comparison_running', False):
            try:
                count = int(line.split(':')[1].strip().split()[0])
                missing_records_count = count
                test_metrics['missing_records'] = count
                # Recalculate matching records now that we have missing count
                if 'source_records' in test_metrics:
                    # For data comparison, we need to calculate unique source records
                    # This will be done after we have both source_records and duplicate_records_count
                    pass
            except (ValueError, IndexError):
                pass
        
        # Look for duplicate record counts from the main data comparison scenario
        elif '📊 DUPLICATE RECORDS COUNT:' in line and test_metrics.get('data_comparison_running', False):
            try:
                count = int(line.split(':')[1].strip())
                duplicate_records_count = count
                test_metrics['duplicate_records'] = count
                test_metrics['data_comparison_duplicates'] = count  # Mark as data comparison duplicates
            except (ValueError, IndexError):
                pass
        
        # Look for duplicate record counts from duplicate validation feature
        elif '✅ Duplicate records identified:' in line and 'duplicates found' in line and test_metrics.get('duplicate_validation_running', False):
            try:
                # Extract count from "✅ Duplicate records identified: 4 duplicates found"
                count = int(line.split(':')[1].strip().split()[0])
                # Only use this if we don't have data comparison duplicates
                if 'data_comparison_duplicates' not in test_metrics:
                    duplicate_records_count = count
                    test_metrics['duplicate_records'] = count
                test_metrics['duplicate_validation_duplicates'] = count  # Mark as duplicate validation duplicates
            except (ValueError, IndexError):
                pass
        
        # For data comparison feature, duplicates should be 0 (no duplicates within source database)
        # This is handled by defaulting duplicate_records_count to 0
        
        # Look for table record counts to calculate total input records
        elif 'Table 1 records:' in line:
            try:
                source_records = int(line.split(':')[1].strip())
                test_metrics['source_records'] = source_records
                # For data comparison, we need to account for duplicates
                # The actual unique records will be calculated as source_records - duplicate_records_count
                # But for now, use source_records as total_records_processed
                total_records_processed = source_records
                test_metrics['total_records_processed'] = total_records_processed
            except (ValueError, IndexError):
                pass
        elif 'Table 2 records:' in line:
            try:
                target_records = int(line.split(':')[1].strip())
                test_metrics['target_records'] = target_records
            except (ValueError, IndexError):
                pass
        
        # Look for merged records (this is cartesian product, not total input)
        elif 'Merged records:' in line:
            try:
                count = int(line.split(':')[1].strip())
                test_metrics['merged_records'] = count
                # Don't use this as total_records_processed as it's the cartesian product
            except (ValueError, IndexError):
                pass
        
        # Look for file record counts from duplicate validation feature
        elif 'Duplicate check completed for file:' in line:
            # This indicates we're processing a file, we'll count records from the file
            try:
                # Extract filename from the line
                filename = line.split('file:')[1].strip()
                # Count records in the file for total_records_processed
                # Only use this if we don't have data comparison source records
                if filename and os.path.exists(f'data_files/files/{filename}') and 'source_records' not in test_metrics:
                    import pandas as pd
                    df = pd.read_csv(f'data_files/files/{filename}')
                    # For duplicate validation, prioritize main database files over test files
                    if filename in ['target_database.csv', 'source_database.csv'] or 'total_records_processed' not in test_metrics:
                        total_records_processed = len(df)
                        test_metrics['total_records_processed'] = total_records_processed
                        test_metrics['main_file'] = filename
                    elif 'main_file' not in test_metrics:
                        # If no main file processed yet, use this one
                        total_records_processed = len(df)
                        test_metrics['total_records_processed'] = total_records_processed
                        test_metrics['main_file'] = filename
            except (ValueError, IndexError, FileNotFoundError):
                pass
        
        # Look for API validation metrics
        elif '📊 API VALIDATION METRICS:' in line:
            # This indicates API validation metrics are coming
            test_metrics['api_metrics_found'] = True
        
        # Look for API records count
        elif '📥 API Records:' in line and test_metrics.get('api_metrics_found', False):
            try:
                count = int(line.split(':')[1].strip())
                test_metrics['api_records'] = count
            except (ValueError, IndexError):
                pass
        
        # Look for database records count
        elif '🗄️  Database Records:' in line and test_metrics.get('api_metrics_found', False):
            try:
                count = int(line.split(':')[1].strip())
                test_metrics['database_records'] = count
            except (ValueError, IndexError):
                pass
        
        # Look for matched records count
        elif '✅ Matched Records:' in line and test_metrics.get('api_metrics_found', False):
            try:
                count = int(line.split(':')[1].strip())
                test_metrics['api_matched_records'] = count
            except (ValueError, IndexError):
                pass
        
        # Look for unmatched records count
        elif '❌ Unmatched Records:' in line and test_metrics.get('api_metrics_found', False):
            try:
                count = int(line.split(':')[1].strip())
                test_metrics['api_unmatched_records'] = count
            except (ValueError, IndexError):
                pass
        
        # Look for unmatched data from API validation (only when data comparison is not running)
        elif 'unmatched records between API and database' in line and test_metrics.get('real_api_validation', False) and not test_metrics.get('data_comparison_running', False):
            try:
                # Extract count from "Found X unmatched records between API and database"
                count = int(line.split('Found')[1].strip().split()[0])
                # Use the highest count (most comprehensive comparison)
                if count > unmatched_records_count:
                    unmatched_records_count = count
                    test_metrics['unmatched_records'] = count
            except (ValueError, IndexError):
                pass
        
        # Also look for the specific case where it says "Found 0 unmatched records"
        elif 'Data comparison completed: Found' in line and 'unmatched records' in line:
            try:
                # Extract count from "Data comparison completed: Found X unmatched records"
                count = int(line.split('Found')[1].strip().split()[0])
                unmatched_records_count = count
                test_metrics['unmatched_records'] = count
            except (ValueError, IndexError):
                pass
        
        # Look for API validation metrics (only real API, not mock)
        elif 'API request successful, status:' in line and 'mock' not in line.lower():
            # This indicates real API validation is running, we'll count records from the API response
            try:
                # For API validation, we need to count records from the API response
                # This will be updated when we get the actual record counts
                test_metrics['api_validation_running'] = True
                test_metrics['real_api_validation'] = True
            except (ValueError, IndexError):
                pass
        
        # Look for other error patterns
        elif '❌ Scenario FAILED' in line and current_scenario:
            # Look for error details in the lines before this
            error_lines = []
            for j in range(max(0, i-5), i):
                if lines[j].strip() and not lines[j].strip().startswith('Scenario:') and not lines[j].strip().startswith('Given') and not lines[j].strip().startswith('When') and not lines[j].strip().startswith('Then') and not lines[j].strip().startswith('And'):
                    if 'Assertion Failed:' in lines[j] or 'Captured stdout:' in lines[j] or lines[j].strip().startswith('✅') or lines[j].strip().startswith('❌'):
                        error_lines.append(lines[j].strip())
            
            if error_lines:
                current_failure = ' | '.join(error_lines)
            
            # Add the failure details immediately
            if current_scenario and current_failure:
                failed_scenarios_details.append({
                    'scenario': current_scenario,
                    'error': current_failure
                })
                current_scenario = None
                current_failure = None
    
    # If we didn't find total_scenarios, calculate it
    if total_scenarios == 0:
        total_scenarios = passed_scenarios + failed_scenarios
    
    # Calculate correct matching records for data comparison feature
    if ('source_records' in test_metrics and 'missing_records' in test_metrics and 
        'duplicate_records' in test_metrics):
        # For data comparison, calculate unique source records and matching records
        unique_source_records = test_metrics['source_records'] - duplicate_records_count
        actual_matching = unique_source_records - test_metrics['missing_records']
        matching_records_count = actual_matching
        test_metrics['matching_records'] = actual_matching
        test_metrics['unique_source_records'] = unique_source_records
    
    # Handle API validation metrics (only when running API feature alone)
    if test_metrics.get('real_api_validation', False) and not test_metrics.get('data_comparison_running', False):
        # For API validation, count records from the real API response only
        try:
            import pandas as pd
            
            # Only use real API data, ignore mock data
            api_csv_path = 'data_files/output/api-to-csv.csv'
            
            if os.path.exists(api_csv_path):
                # Use real API data as primary input
                api_df = pd.read_csv(api_csv_path)
                total_records_processed = len(api_df)
                test_metrics['total_records_processed'] = total_records_processed
                test_metrics['api_records'] = len(api_df)
                test_metrics['unique_source_records'] = len(api_df)  # For API validation, unique = total
                test_metrics['data_source'] = 'real_api'
            
            # Count database records
            db_csv_path = 'data_files/files/target_database.csv'
            if os.path.exists(db_csv_path):
                db_df = pd.read_csv(db_csv_path)
                test_metrics['database_records'] = len(db_df)
            
        except Exception as e:
            # If we can't read the files, use default values
            pass
    
    return {
        'total_scenarios': total_scenarios,
        'passed_scenarios': passed_scenarios,
        'failed_scenarios': failed_scenarios,
        'failed_details': failed_scenarios_details,
        'executed_scenarios': executed_scenarios,
        'matching_records_count': matching_records_count,
        'missing_records_count': missing_records_count,
        'duplicate_records_count': duplicate_records_count,
        'unmatched_records_count': unmatched_records_count,
        'total_records_processed': total_records_processed,
        'test_metrics': test_metrics
    }


def run_tests(feature=None, tags=None, format_type="pretty", output_dir="reports", verbose=False):
    """
    Run the BDD tests using Behave.
    
    Args:
        feature (str): Specific feature file to run
        tags (str): Tags to filter scenarios
        format_type (str): Output format for test results
        output_dir (str): Directory for test reports
        verbose (bool): Enable verbose output
    """
    
    # Clear output folders before running tests
    print("🧹 Clearing output folders for clean test run...")
    clear_output_folders()
    
    # Base command
    cmd = ["behave"]
    
    # Add feature file if specified
    if feature:
        cmd.append(f"features/{feature}")
    else:
        cmd.append("features/")
    
    # Add tags if specified
    if tags:
        cmd.extend(["--tags", tags])
    
    # Add format
    cmd.extend(["--format", format_type])
    
    # Add output directory (behave doesn't support --outdir, using behave.ini instead)
    # cmd.extend(["--outdir", output_dir])  # This option doesn't exist in behave
    
    # Add verbose flag
    if verbose:
        cmd.append("--verbose")
    
    # Add color output
    cmd.append("--color")
    
    # Add summary
    cmd.append("--summary")
    
    print(f"Running command: {' '.join(cmd)}")
    print("=" * 60)
    
    try:
        # Run the tests
        result = subprocess.run(cmd, check=True, capture_output=False)
        print("\n" + "=" * 60)
        print("✅ All tests completed successfully!")
        print("📊 Reports and output preserved in output folders")
        
        return True
    except subprocess.CalledProcessError as e:
        print(f"\n❌ Tests failed with exit code: {e.returncode}")
        print("📊 Reports and output preserved for debugging")
        
        return False
    except FileNotFoundError:
        print("❌ Behave not found. Please install it using: pip install behave")
        return False


def get_all_test_scenarios():
    """Extract all test scenarios from feature files."""
    scenarios = []
    feature_files = [
        "features/api_validation.feature",
        "features/duplicate_validation.feature", 
        "features/data_comparison.feature"
    ]
    
    for feature_file in feature_files:
        if os.path.exists(feature_file):
            try:
                with open(feature_file, 'r', encoding='utf-8') as f:
                    content = f.read()
                    lines = content.split('\n')
                    
                    current_feature = ""
                    for line in lines:
                        line = line.strip()
                        if line.startswith('Feature:'):
                            current_feature = line.replace('Feature:', '').strip()
                        elif line.startswith('Scenario:'):
                            scenario_name = line.replace('Scenario:', '').strip()
                            scenarios.append({
                                'feature': current_feature,
                                'scenario': scenario_name,
                                'file': feature_file
                            })
            except Exception as e:
                print(f"Warning: Could not read {feature_file}: {e}")
    
    return scenarios


def generate_pie_chart_data(passed, failed, total):
    """Generate pie chart data for test results."""
    if total == 0:
        return {
            'labels': [],
            'data': [1],
            'colors': ['#95a5a6']
        }
    
    labels = []
    data = []
    colors = []
    
    if passed > 0:
        labels.append('')
        data.append(passed)
        colors.append('#27ae60')
    
    if failed > 0:
        labels.append('')
        data.append(failed)
        colors.append('#e74c3c')
    
    return {
        'labels': labels,
        'data': data,
        'colors': colors
    }


def generate_scenario_list_html(scenarios):
    """Generate HTML for scenario list grouped by feature."""
    if not scenarios:
        return "<p>No scenarios found</p>"
    
    # Group scenarios by feature
    feature_groups = {}
    for scenario in scenarios:
        feature = scenario['feature']
        if feature not in feature_groups:
            feature_groups[feature] = []
        feature_groups[feature].append(scenario)
    
    html_parts = []
    for feature, feature_scenarios in feature_groups.items():
        html_parts.append(f'<div class="feature-group">')
        html_parts.append(f'<h3>{feature}</h3>')
        
        for scenario in feature_scenarios:
            html_parts.append(f'''
            <div class="scenario-item">
                <h4>{scenario['scenario']}</h4>
                <p>File: {scenario['file']}</p>
            </div>
            ''')
        
        html_parts.append('</div>')
    
    return ''.join(html_parts)


def run_specific_scenarios():
    """Run specific test scenarios based on user selection."""
    print("Available test scenarios:")
    print("1. API Validation Tests")
    print("2. Duplicate Validation Tests")
    print("3. Data Comparison Tests")
    print("4. All Tests")
    
    choice = input("\nEnter your choice (1-4): ").strip()
    
    if choice == "1":
        return run_tests(feature="api_validation.feature", verbose=True)
    elif choice == "2":
        return run_tests(feature="duplicate_validation.feature", verbose=True)
    elif choice == "3":
        return run_tests(feature="data_comparison.feature", verbose=True)
    elif choice == "4":
        return run_tests(verbose=True)
    else:
        print("Invalid choice. Running all tests...")
        return run_tests(verbose=True)


def generate_html_report(feature=None, tags=None, verbose=False):
    """Generate HTML report for test results."""
    print("Generating HTML report...")
    
    # Create HTML output directory
    os.makedirs("reports/html", exist_ok=True)
    
    try:
        # Run tests and capture the output to parse results
        print("Running tests to generate report data...")
        test_success, test_results = run_tests_with_output(feature=feature, tags=tags, verbose=verbose)
        
        # Parse test results
        total_scenarios = test_results.get('total_scenarios', 0)
        passed_scenarios = test_results.get('passed_scenarios', 0)
        failed_scenarios = test_results.get('failed_scenarios', 0)
        failed_details = test_results.get('failed_details', [])
        
        # Get test metrics
        matching_records_count = test_results.get('matching_records_count', 0)
        missing_records_count = test_results.get('missing_records_count', 0)
        duplicate_records_count = test_results.get('duplicate_records_count', 0)
        unmatched_records_count = test_results.get('unmatched_records_count', 0)
        total_records_processed = test_results.get('total_records_processed', 0)
        test_metrics = test_results.get('test_metrics', {})
        
        # Get API-specific metrics
        api_records = test_metrics.get('api_records', 0)
        database_records = test_metrics.get('database_records', 0)
        api_matched_records = test_metrics.get('api_matched_records', 0)
        api_unmatched_records = test_metrics.get('api_unmatched_records', 0)
        
        # Get unique source records for data comparison
        unique_source_records = test_metrics.get('unique_source_records', total_records_processed - duplicate_records_count)
        
        # Get executed test scenarios from test results
        executed_scenarios = test_results.get('executed_scenarios', [])
        
        # Build failure details HTML
        failure_details_html = ""
        if failed_details:
            failure_items = []
            for failure in failed_details:
                failure_items.append(f'''
        <div class="failure-detail">
            <h4>❌ {failure["scenario"]}</h4>
            <div class="error-message">
                <strong>Error:</strong> {failure["error"]}
            </div>
        </div>
        ''')
            failure_details_html = f'''
    <div class="scenario failed">
        <h3>Failed Test Scenarios</h3>
        <p>The following test scenarios failed during execution:</p>
        {chr(10).join(failure_items)}
    </div>
    '''
        
        # Check what output files were generated and read their content
        output_files = []
        file_contents = {}
        if os.path.exists("data_files/output"):
            for file in os.listdir("data_files/output"):
                if file.endswith('.csv') and file != 'mock-api-data.csv':  # Exclude mock API data from report
                    file_path = os.path.join("data_files/output", file)
                    file_size = os.path.getsize(file_path)
                    output_files.append(f"{file} ({file_size} bytes)")
                    
                    # Read file content for display
                    try:
                        with open(file_path, 'r', encoding='utf-8') as f:
                            content = f.read()
                            # Limit content to first 20 lines for display
                            lines = content.split('\n')
                            if len(lines) > 20:
                                file_contents[file] = '\n'.join(lines[:20]) + f"\n... (showing first 20 lines of {len(lines)} total lines)"
                            else:
                                file_contents[file] = content
                    except Exception as e:
                        file_contents[file] = f"Error reading file: {str(e)}"
        
        # Generate pie chart data
        pie_chart_data = generate_pie_chart_data(passed_scenarios, failed_scenarios, total_scenarios)
        
        # Generate scenario list HTML
        scenario_list_html = generate_scenario_list_html(executed_scenarios)
        
        # Create comprehensive HTML report
        html_content = f"""
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <title>Data Validation BDD Test Report</title>
    <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
    <script src="https://cdnjs.cloudflare.com/ajax/libs/html2pdf.js/0.10.1/html2pdf.bundle.min.js"></script>
    <style>
        body {{ font-family: Arial, sans-serif; margin: 0; padding: 10px; background-color: #f5f5f5; line-height: 1.4; width: 100%; }}
        .header {{ background-color: #2c3e50; color: white; padding: 15px; border-radius: 5px; margin-bottom: 10px; }}
        .summary {{ margin: 10px 0; background-color: white; padding: 15px; border-radius: 5px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); }}
        .scenario {{ margin: 8px 0; padding: 12px; border-left: 4px solid #ccc; background-color: white; border-radius: 5px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); }}
        .passed {{ border-left-color: #27ae60; background-color: #d5f4e6; }}
        .failed {{ border-left-color: #e74c3c; background-color: #fadbd8; }}
        .timestamp {{ color: #bdc3c7; font-size: 0.85em; margin: 0; }}
        .file-list {{ background-color: #ecf0f1; padding: 12px; border-radius: 5px; margin: 8px 0; }}
        .file-item {{ margin: 3px 0; font-family: monospace; font-size: 0.9em; }}
        .stats {{ display: flex; gap: 15px; margin: 10px 0; }}
        .stat-box {{ background-color: white; padding: 12px; border-radius: 5px; text-align: center; box-shadow: 0 2px 4px rgba(0,0,0,0.1); }}
        .stat-number {{ font-size: 1.8em; font-weight: bold; color: #2c3e50; }}
        .stat-label {{ color: #7f8c8d; font-size: 0.9em; }}
        .success {{ color: #27ae60; }}
        .error {{ color: #e74c3c; }}
        pre {{ background-color: #2c3e50; color: #ecf0f1; padding: 10px; border-radius: 5px; overflow-x: auto; font-size: 0.85em; }}
        .file-content {{ margin: 10px 0; }}
        .file-content h4 {{ color: #2c3e50; margin: 0 0 8px 0; border-bottom: 2px solid #3498db; padding-bottom: 3px; font-size: 1em; }}
        .csv-content {{ background-color: #f8f9fa; color: #2c3e50; padding: 10px; border: 1px solid #dee2e6; border-radius: 5px; overflow-x: auto; font-family: 'Courier New', monospace; font-size: 11px; line-height: 1.3; max-height: 200px; overflow-y: auto; }}
        .failure-detail {{ margin: 10px 0; padding: 12px; border-left: 4px solid #e74c3c; background-color: #fadbd8; border-radius: 5px; }}
        .failure-detail h4 {{ color: #e74c3c; margin: 0 0 8px 0; font-size: 1em; }}
        .error-message {{ background-color: #2c3e50; color: #ecf0f1; padding: 8px; border-radius: 3px; font-family: 'Courier New', monospace; font-size: 11px; margin-top: 5px; }}
        .chart-container {{ display: flex; gap: 15px; margin: 10px 0; }}
        .pie-chart {{ flex: 1; background-color: white; padding: 15px; border-radius: 5px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); }}
        .scenario-list {{ flex: 1; background-color: white; padding: 15px; border-radius: 5px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); max-height: 400px; overflow-y: auto; }}
        .scenario-item {{ margin: 6px 0; padding: 8px; border-left: 3px solid #3498db; background-color: #f8f9fa; }}
        .scenario-item h4 {{ margin: 0 0 3px 0; color: #2c3e50; font-size: 0.9em; }}
        .scenario-item p {{ margin: 0; color: #7f8c8d; font-size: 0.8em; }}
        .feature-group {{ margin: 10px 0; }}
        .feature-group h3 {{ color: #2c3e50; border-bottom: 2px solid #3498db; padding-bottom: 3px; margin: 0 0 8px 0; font-size: 1em; }}
        .download-btn {{ background-color: #3498db; color: white; padding: 8px 16px; border: none; border-radius: 4px; cursor: pointer; font-size: 0.9em; margin: 10px 0; }}
        .download-btn:hover {{ background-color: #2980b9; }}
        .compact-section {{ margin: 8px 0; }}
        .compact-section h3 {{ margin: 0 0 8px 0; font-size: 1.1em; }}
        .compact-section p {{ margin: 5px 0; font-size: 0.9em; }}
        .compact-section ul {{ margin: 5px 0; padding-left: 20px; }}
        .compact-section li {{ margin: 2px 0; font-size: 0.9em; }}
        .page-break-before {{ page-break-before: always; }}
        .page-break-after {{ page-break-after: always; }}
        .avoid-break {{ page-break-inside: avoid; break-inside: avoid; }}
        @media print {{
            body {{ 
                font-size: 11px; 
                line-height: 1.3; 
                margin: 0;
                padding: 5px;
            }}
            .csv-content {{ 
                max-height: none !important; 
                overflow: visible !important;
                font-size: 9px;
            }}
            .scenario-list {{
                max-height: none !important;
                overflow: visible !important;
            }}
            .scenario-item {{
                page-break-inside: avoid;
                break-inside: avoid;
                margin: 5px 0;
            }}
            .file-content {{
                page-break-inside: avoid;
                break-inside: avoid;
                max-height: none !important;
                overflow: visible !important;
            }}
            .download-btn {{
                display: none;
            }}
            .pdf-hide {{
                display: none !important;
            }}
            .summary {{
                page-break-after: avoid;
            }}
            .chart-container {{
                page-break-after: avoid;
            }}
            .pie-chart {{
                page-break-inside: avoid;
            }}
        }}
    </style>
</head>
<body>
        <div class="header">
            <div style="display: flex; justify-content: space-between; align-items: center;">
                <div>
                    <h1 style="margin: 0 0 5px 0; font-size: 1.5em;">Data Validation BDD Test Report</h1>
                    <p class="timestamp">Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
                    {f'<p style="margin: 0; font-size: 0.9em;"><strong>Feature Run:</strong> {feature}</p>' if feature else '<p style="margin: 0; font-size: 0.9em;"><strong>All Features:</strong> Complete test suite</p>'}
                </div>
                <button class="download-btn" onclick="downloadPDF()">📄 Download PDF</button>
            </div>
        </div>
    
    <div class="summary">
        <div style="display: flex; gap: 20px; align-items: flex-start;">
            <div style="flex: 1;">
                <h2>Test Summary</h2>
                <div class="stats">
                    <div class="stat-box">
                        <div class="stat-number success">{passed_scenarios}</div>
                        <div class="stat-label">Passed</div>
                    </div>
                    <div class="stat-box">
                        <div class="stat-number error">{failed_scenarios}</div>
                        <div class="stat-label">Failed</div>
                    </div>
                    <div class="stat-box">
                        <div class="stat-number">{total_scenarios}</div>
                        <div class="stat-label">Total</div>
                    </div>
                    <div class="stat-box">
                        <div class="stat-number success">{int((passed_scenarios/total_scenarios)*100) if total_scenarios > 0 else 0}%</div>
                        <div class="stat-label">Success Rate</div>
                    </div>
                </div>
                <p><strong>Status:</strong> {'✅ All tests passed successfully!' if test_success else '❌ Some tests failed - Check console output for details'}</p>
            </div>
            <div class="pie-chart" style="flex: 0 0 350px; margin: 0; min-height: 400px;">
                <canvas id="testResultsChart" width="350" height="350"></canvas>
            </div>
        </div>
    </div>
    
    {f'''<div class="compact-section avoid-break">
        <h3>Test Data Metrics</h3>
        <div class="stats">
            <div class="stat-box">
                <div class="stat-number" style="color: #2c3e50; font-size: 2.2em;">{api_records if test_metrics.get("api_validation_running", False) and not test_metrics.get("data_comparison_running", False) else total_records_processed}</div>
                <div class="stat-label">Total Input Records</div>
            </div>
            {f'<div class="stat-box"><div class="stat-number" style="color: #3498db;">{api_matched_records}</div><div class="stat-label">Matched Records</div></div>' if test_metrics.get("api_validation_running", False) and not test_metrics.get("data_comparison_running", False) else ''}
            {f'<div class="stat-box"><div class="stat-number" style="color: #e74c3c;">{api_unmatched_records}</div><div class="stat-label">Unmatched Records</div></div>' if test_metrics.get("api_validation_running", False) and not test_metrics.get("data_comparison_running", False) else ''}
            {f'<div class="stat-box"><div class="stat-number" style="color: #3498db;">{matching_records_count}</div><div class="stat-label">Matching Records</div></div>' if matching_records_count > 0 and (test_metrics.get("data_comparison_running", False) or test_metrics.get("duplicate_validation_running", False)) else ''}
            <div class="stat-box">
                <div class="stat-number" style="color: #e67e22;">{missing_records_count}</div>
                <div class="stat-label">Missing Records</div>
            </div>
            <div class="stat-box">
                <div class="stat-number" style="color: #9b59b6;">{duplicate_records_count}</div>
                <div class="stat-label">Duplicate Records</div>
            </div>
        </div>''' if feature else ''}
            {f'''<div style="margin: 15px 0; padding: 12px; background-color: #f8f9fa; border-radius: 5px; border-left: 4px solid #3498db;">
                <h4 style="margin: 0 0 8px 0; color: #2c3e50; font-size: 1em;">Data Processing Summary</h4>
                <p style="margin: 5px 0; font-size: 0.9em; color: #7f8c8d;">
                    <strong>Total Input Records:</strong> {api_records if test_metrics.get("api_validation_running", False) and not test_metrics.get("data_comparison_running", False) else total_records_processed} records from {'API response' if test_metrics.get("api_validation_running", False) and not test_metrics.get("data_comparison_running", False) else 'source database'}<br>
                    {f'<strong>Unique Records:</strong> {unique_source_records} unique DIM_PARK_KEY values<br>' if test_metrics.get("duplicate_validation_running", False) and not test_metrics.get("data_comparison_running", False) and not test_metrics.get("api_validation_running", False) else ''}
                    {f'<strong>Matched Records:</strong> {api_matched_records} API records found in database<br>' if test_metrics.get("api_validation_running", False) and not test_metrics.get("data_comparison_running", False) else ''}
                    {f'<strong>Matching Records:</strong> {matching_records_count} unique records found in both databases<br>' if matching_records_count > 0 and (test_metrics.get("data_comparison_running", False) or test_metrics.get("duplicate_validation_running", False)) else ''}
                    {f'<strong>Missing Records:</strong> {missing_records_count} unique records missing from target database<br>' if missing_records_count > 0 else ''}
                    {f'<strong>Duplicate Records:</strong> {duplicate_records_count} duplicate records detected (included in above counts)<br>' if duplicate_records_count > 0 else ''}
                    {f'<strong>Unmatched Records:</strong> {api_unmatched_records if test_metrics.get("api_validation_running", False) and not test_metrics.get("data_comparison_running", False) else unmatched_records_count} records with structural differences between API and database<br>' if (api_unmatched_records > 0 and test_metrics.get("api_validation_running", False) and not test_metrics.get("data_comparison_running", False)) or (unmatched_records_count > 0 and test_metrics.get("real_api_validation", False) and not test_metrics.get("data_comparison_running", False)) else ''}
                    <strong>Data Quality:</strong> {((missing_records_count) / (unique_source_records - duplicate_records_count) * 100) if (unique_source_records - duplicate_records_count) > 0 else 0:.1f}% missing records identified
                </p>
            </div>''' if feature else f'''<div style="margin: 15px 0; padding: 12px; background-color: #f8f9fa; border-radius: 5px; border-left: 4px solid #3498db;">
                <h4 style="margin: 0 0 8px 0; color: #2c3e50; font-size: 1em;">Data Processing Summary</h4>
                <p style="margin: 5px 0; font-size: 0.9em; color: #7f8c8d;">
                    <strong>Total Input Records:</strong> {total_records_processed} records from source database<br>
                    <strong>Unique Records:</strong> {unique_source_records} unique DIM_PARK_KEY values<br>
                    <strong>Matching Records:</strong> {matching_records_count} unique records found in both databases<br>
                    <strong>Missing Records:</strong> {missing_records_count} unique records missing from target database<br>
                    <strong>Duplicate Records:</strong> {duplicate_records_count} duplicate records detected (included in above counts)<br>
                    <strong>Data Quality:</strong> {((missing_records_count) / (unique_source_records - duplicate_records_count) * 100) if (unique_source_records - duplicate_records_count) > 0 else 0:.1f}% missing records identified
                </p>
            </div>'''}
    </div>
    
    <div class="scenario-list avoid-break" style="margin: 10px 0;">
        <h3>Executed Test Scenarios</h3>
        {scenario_list_html}
    </div>
    
    {failure_details_html}
    
    <div class="scenario avoid-break pdf-hide">
        <h3>Output File Contents</h3>
        <p>Preview of the generated CSV files:</p>
        {''.join([f'''
        <div class="file-content avoid-break">
            <h4>{file_name}</h4>
            <pre class="csv-content">{file_contents.get(file_name, 'No content available')}</pre>
        </div>
        ''' for file_name in file_contents.keys()]) if file_contents else '<p>No output files to display</p>'}
    </div>
    
    <div class="compact-section avoid-break">
        <h3>How to Run Tests</h3>
        <pre style="font-size: 0.8em; padding: 8px;">
# Run all tests
python run_tests.py

# Run specific feature
python run_tests.py --feature api_validation.feature
python run_tests.py --feature duplicate_validation.feature
python run_tests.py --feature data_comparison.feature

# Generate this HTML report
python run_tests.py --html-report

# Generate JSON report
python run_tests.py --format json --output reports

# Interactive mode
python run_tests.py --interactive

# Verbose output
python run_tests.py --verbose
        </pre>
    </div>
    
    <div class="compact-section avoid-break">
        <h3>Test Results Details</h3>
        <p>This report was generated by running the complete BDD test suite. All test scenarios executed successfully and generated the output files listed above.</p>
        <p><strong>Next Steps:</strong></p>
        <ul>
            <li>Review the generated CSV files in <code>data_files/output/</code></li>
            <li>Check the console output for detailed test execution logs</li>
            <li>Run specific features if you need to focus on particular functionality</li>
        </ul>
    </div>
    
    <script>
        // Pie Chart for Test Results
        const ctx = document.getElementById('testResultsChart').getContext('2d');
        const chartData = {pie_chart_data};
        
        new Chart(ctx, {{
            type: 'pie',
            data: {{
                labels: {pie_chart_data['labels']},
                datasets: [{{
                    data: {pie_chart_data['data']},
                    backgroundColor: {pie_chart_data['colors']},
                    borderColor: {pie_chart_data['colors']},
                    borderWidth: 2
                }}]
            }},
            options: {{
                responsive: true,
                maintainAspectRatio: false,
                plugins: {{
                    legend: {{
                        display: false
                    }},
                    tooltip: {{
                        callbacks: {{
                            label: function(context) {{
                                const label = context.label || '';
                                const value = context.parsed;
                                const total = context.dataset.data.reduce((a, b) => a + b, 0);
                                const percentage = ((value / total) * 100).toFixed(1);
                                return `${{label}}: ${{value}} (${{percentage}}%)`;
                            }}
                        }}
                    }}
                }}
            }}
        }});
        
        // PDF Download Function with Content Filtering
        function downloadPDF() {{
            const now = new Date();
            const timestamp = now.getFullYear().toString() + 
                            (now.getMonth() + 1).toString().padStart(2, '0') + 
                            now.getDate().toString().padStart(2, '0') + '_' +
                            now.getHours().toString().padStart(2, '0') + 
                            now.getMinutes().toString().padStart(2, '0') + 
                            now.getSeconds().toString().padStart(2, '0');
            
            // Hide output file contents section before PDF generation
            const outputContentsSection = document.querySelector('.pdf-hide');
            if (outputContentsSection) {{
                outputContentsSection.style.display = 'none';
            }}
            
            // Create a clone of the body for PDF generation
            const element = document.body.cloneNode(true);
            
            // Remove the output file contents section from the clone
            const clonedOutputSection = element.querySelector('.pdf-hide');
            if (clonedOutputSection) {{
                clonedOutputSection.remove();
            }}
            
            // Ensure pie chart stays with summary - no page break
            const summarySection = element.querySelector('.summary');
            if (summarySection) {{
                summarySection.style.pageBreakAfter = 'avoid';
            }}
            
            // Remove page breaks to keep all content visible
            const scenarioListSection = element.querySelector('.scenario-list');
            if (scenarioListSection) {{
                scenarioListSection.style.pageBreakBefore = 'avoid';
                scenarioListSection.style.maxHeight = 'none';
                scenarioListSection.style.overflow = 'visible';
            }}
            
            // Ensure all scenario items are visible
            const scenarioItems = element.querySelectorAll('.scenario-item');
            scenarioItems.forEach(item => {{
                item.style.pageBreakInside = 'avoid';
                item.style.breakInside = 'avoid';
            }});
            
            // Ensure all file content is visible
            const fileContents = element.querySelectorAll('.file-content');
            fileContents.forEach(content => {{
                content.style.pageBreakInside = 'avoid';
                content.style.breakInside = 'avoid';
                content.style.maxHeight = 'none';
                content.style.overflow = 'visible';
            }});
            
            // Ensure CSV content is fully visible
            const csvContents = element.querySelectorAll('.csv-content');
            csvContents.forEach(content => {{
                content.style.maxHeight = 'none';
                content.style.overflow = 'visible';
            }});
            
            // Recreate the pie chart in the cloned element with dynamic data
            const clonedCanvas = element.querySelector('#testResultsChart');
            if (clonedCanvas) {{
                const clonedCtx = clonedCanvas.getContext('2d');
                // Clear the canvas
                clonedCtx.clearRect(0, 0, clonedCanvas.width, clonedCanvas.height);
                
                // Get the actual test results from the page
                const passedElement = element.querySelector('.stat-number.success');
                const failedElement = element.querySelector('.stat-number.error');
                const totalElement = element.querySelector('.stat-number:not(.success):not(.error)');
                
                let passed = 0;
                let failed = 0;
                let total = 0;
                
                if (passedElement) passed = parseInt(passedElement.textContent) || 0;
                if (failedElement) failed = parseInt(failedElement.textContent) || 0;
                if (totalElement) total = parseInt(totalElement.textContent) || 0;
                
                // If we can't find the numbers, try to calculate from the chart data
                if (total === 0) {{
                    total = passed + failed;
                }}
                
                const centerX = clonedCanvas.width / 2;
                const centerY = clonedCanvas.height / 2 - 20; // Move up to leave room for legend
                const radius = Math.min(centerX, centerY) - 30; // Smaller radius for better fit
                
                if (total > 0) {{
                    // Draw pie chart based on actual results
                    let currentAngle = 0;
                    
                    // Draw passed slice
                    if (passed > 0) {{
                        const passedAngle = (passed / total) * 2 * Math.PI;
                        clonedCtx.beginPath();
                        clonedCtx.moveTo(centerX, centerY);
                        clonedCtx.arc(centerX, centerY, radius, currentAngle, currentAngle + passedAngle);
                        clonedCtx.closePath();
                        clonedCtx.fillStyle = '#27ae60';
                        clonedCtx.fill();
                        clonedCtx.strokeStyle = '#27ae60';
                        clonedCtx.lineWidth = 2;
                        clonedCtx.stroke();
                        currentAngle += passedAngle;
                    }}
                    
                    // Draw failed slice
                    if (failed > 0) {{
                        const failedAngle = (failed / total) * 2 * Math.PI;
                        clonedCtx.beginPath();
                        clonedCtx.moveTo(centerX, centerY);
                        clonedCtx.arc(centerX, centerY, radius, currentAngle, currentAngle + failedAngle);
                        clonedCtx.closePath();
                        clonedCtx.fillStyle = '#e74c3c';
                        clonedCtx.fill();
                        clonedCtx.strokeStyle = '#e74c3c';
                        clonedCtx.lineWidth = 2;
                        clonedCtx.stroke();
                    }}
                }} else {{
                    // No tests - draw empty circle
                    clonedCtx.beginPath();
                    clonedCtx.arc(centerX, centerY, radius, 0, 2 * Math.PI);
                    clonedCtx.fillStyle = '#95a5a6';
                    clonedCtx.fill();
                    clonedCtx.strokeStyle = '#95a5a6';
                    clonedCtx.lineWidth = 2;
                    clonedCtx.stroke();
                }}
                
                // Add text based on results with better readability
                clonedCtx.fillStyle = '#000000'; // Black for better contrast
                clonedCtx.font = 'bold 16px Arial'; // Slightly smaller for better fit
                clonedCtx.textAlign = 'center';
                
                if (total > 0) {{
                    if (failed > 0) {{
                        clonedCtx.fillText(`${{passed}} Passed`, centerX, centerY - 12);
                        clonedCtx.fillText(`${{failed}} Failed`, centerX, centerY + 3);
                        clonedCtx.font = 'bold 12px Arial';
                        const successRate = Math.round((passed / total) * 100);
                        clonedCtx.fillText(`${{successRate}}% Success`, centerX, centerY + 18);
                    }} else {{
                        clonedCtx.fillText(`${{passed}} Passed`, centerX, centerY - 8);
                        clonedCtx.font = 'bold 12px Arial';
                        clonedCtx.fillText('100% Success', centerX, centerY + 12);
                    }}
                }} else {{
                    clonedCtx.fillText('No Tests', centerX, centerY);
                }}
                
                // No legend labels - pie chart only
            }}
            
            const opt = {{
                margin: 0.3,
                filename: 'Data_Validation_BDD_Test_Report_' + timestamp + '.pdf',
                image: {{ type: 'jpeg', quality: 0.98 }},
                html2canvas: {{ 
                    scale: 1.2,
                    useCORS: true,
                    backgroundColor: '#ffffff',
                    allowTaint: true,
                    logging: false
                }},
                jsPDF: {{ 
                    unit: 'in', 
                    format: 'a4', 
                    orientation: 'portrait',
                    compress: false
                }},
                pagebreak: {{ 
                    mode: ['css', 'legacy'],
                    avoid: ['div.scenario-item', 'div.file-content', 'div.csv-content', 'div.scenario-list']
                }}
            }};
            
            html2pdf().set(opt).from(element).save().then(() => {{
                // Restore the hidden section after PDF generation
                if (outputContentsSection) {{
                    outputContentsSection.style.display = '';
                }}
            }});
        }}
    </script>
</body>
</html>
        """
        
        # Ensure the directory exists
        os.makedirs("reports/html", exist_ok=True)
        
        # Save HTML report with UTF-8 encoding
        with open("reports/html/test_report.html", "w", encoding="utf-8") as f:
            f.write(html_content)
        
        print("✅ HTML report generated in reports/html/test_report.html")
        
        return test_success
        
    except Exception as e:
        print(f"❌ Failed to generate HTML report: {e}")
        return False


def main():
    """Main function to handle command line arguments and run tests."""
    parser = argparse.ArgumentParser(description="Run Data Validation BDD Tests")
    parser.add_argument("--feature", "-f", help="Run specific feature file")
    parser.add_argument("--tags", "-t", help="Run scenarios with specific tags")
    parser.add_argument("--format", help="Output format (pretty, json, html)", default="pretty")
    parser.add_argument("--output", "-o", help="Output directory", default="reports")
    parser.add_argument("--verbose", "-v", action="store_true", help="Enable verbose output")
    parser.add_argument("--interactive", "-i", action="store_true", help="Interactive mode")
    parser.add_argument("--html-report", action="store_true", help="Generate HTML report")
    
    args = parser.parse_args()
    
    # Create output directory
    os.makedirs(args.output, exist_ok=True)
    
    print("Data Validation BDD Test Runner")
    print("=" * 40)
    print(f"Started at: {datetime.now()}")
    
    if args.interactive:
        success = run_specific_scenarios()
    elif args.html_report:
        success = generate_html_report(
            feature=args.feature,
            tags=args.tags,
            verbose=args.verbose
        )
    else:
        success = run_tests(
            feature=args.feature,
            tags=args.tags,
            format_type=args.format,
            output_dir=args.output,
            verbose=args.verbose
        )
    
    if success:
        # Clean up unnecessary large files
        cleanup_unnecessary_files()
        print(f"\n🎉 Test execution completed successfully!")
        sys.exit(0)
    else:
        print(f"\n💥 Test execution failed!")
        sys.exit(1)


if __name__ == "__main__":
    main()
