"""
Behave environment configuration for data validation BDD tests.
This file contains setup and teardown methods that run before and after scenarios.
"""

import os
import shutil
from datetime import datetime


def before_all(context):
    """Setup that runs once before all tests."""
    print("=" * 60)
    print("Starting Data Validation BDD Test Suite")
    print("=" * 60)
    
    # Create necessary directories
    directories = [
        'data_files/files',
        'data_files/output',
        'reports',
        'logs'
    ]
    
    for directory in directories:
        os.makedirs(directory, exist_ok=True)
        print(f"Created directory: {directory}")
    
    # Initialize test context
    context.test_start_time = datetime.now()
    context.test_results = {
        'total_scenarios': 0,
        'passed_scenarios': 0,
        'failed_scenarios': 0,
        'skipped_scenarios': 0
    }
    
    print(f"Test suite started at: {context.test_start_time}")
    print("=" * 60)


def before_scenario(context, scenario):
    """Setup that runs before each scenario."""
    print(f"\nStarting scenario: {scenario.name}")
    print("-" * 40)
    
    # Increment total scenarios counter
    context.test_results['total_scenarios'] += 1
    
    # Initialize scenario-specific context
    context.scenario_start_time = datetime.now()
    context.scenario_data = {}


def after_scenario(context, scenario):
    """Cleanup that runs after each scenario."""
    scenario_end_time = datetime.now()
    scenario_duration = scenario_end_time - context.scenario_start_time
    
    print(f"Scenario completed in: {scenario_duration}")
    
    # Update test results based on scenario status
    if scenario.status == "passed":
        context.test_results['passed_scenarios'] += 1
        print("✅ Scenario PASSED")
    elif scenario.status == "failed":
        context.test_results['failed_scenarios'] += 1
        print("❌ Scenario FAILED")
    else:
        context.test_results['skipped_scenarios'] += 1
        print("⏭️  Scenario SKIPPED")
    
    # Clean up scenario-specific files if needed
    cleanup_scenario_files(context, scenario)


def after_all(context):
    """Cleanup that runs once after all tests."""
    test_end_time = datetime.now()
    total_duration = test_end_time - context.test_start_time
    
    print("\n" + "=" * 60)
    print("Data Validation BDD Test Suite Completed")
    print("=" * 60)
    print(f"Test suite finished at: {test_end_time}")
    print(f"Total duration: {total_duration}")
    print("\nTest Results Summary:")
    print(f"  Total scenarios: {context.test_results['total_scenarios']}")
    print(f"  Passed: {context.test_results['passed_scenarios']}")
    print(f"  Failed: {context.test_results['failed_scenarios']}")
    print(f"  Skipped: {context.test_results['skipped_scenarios']}")
    
    # Calculate pass rate
    if context.test_results['total_scenarios'] > 0:
        pass_rate = (context.test_results['passed_scenarios'] / context.test_results['total_scenarios']) * 100
        print(f"  Pass rate: {pass_rate:.2f}%")
    
    print("=" * 60)


def cleanup_scenario_files(context, scenario):
    """Clean up files created during a scenario (now handled by run_tests.py)."""
    # File cleanup is now handled automatically by the test runner
    # This function is kept for compatibility but does nothing
    pass


def before_feature(context, feature):
    """Setup that runs before each feature."""
    print(f"\n🚀 Starting feature: {feature.name}")
    print("=" * 60)


def after_feature(context, feature):
    """Cleanup that runs after each feature."""
    print(f"\n✅ Completed feature: {feature.name}")
    print("=" * 60)
