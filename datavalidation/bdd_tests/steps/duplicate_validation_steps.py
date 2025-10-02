from behave import given, when, then
import pandas as pd
import os
from data_validation_helpers.duplicate_checker import DuplicateChecker


@given('I have a CSV file with database records')
def step_given_csv_file(context):
    context.data_files_path = './data_files/files/'


@given('the file is located in the data_files/files directory')
def step_given_file_location(context):
    context.duplicate_checker = DuplicateChecker(context.data_files_path)


@given('I have a CSV file "{filename}" with clean data')
def step_given_clean_csv_file(context, filename):
    context.filename = filename
    context.file_path = os.path.join(context.data_files_path, filename)
    context.duplicate_checker = DuplicateChecker(context.data_files_path)


@given('I have a CSV file "{filename}" with duplicate records')
def step_given_duplicate_csv_file(context, filename):
    context.filename = filename
    context.file_path = os.path.join(context.data_files_path, filename)
    context.duplicate_checker = DuplicateChecker(context.data_files_path)


@given('I have duplicate records in "{filename}"')
def step_given_duplicate_records_file(context, filename):
    context.duplicate_file = filename
    context.duplicate_file_path = os.path.join('./data_files/output/', filename)


@given('I want to combine records by "{col1}" and "{col2}"')
def step_given_combine_columns(context, col1, col2):
    context.combine_columns = [col1, col2]


@given('I have a CSV file "{filename}" that does not exist')
def step_given_nonexistent_file(context, filename):
    context.filename = filename
    context.file_path = os.path.join(context.data_files_path, filename)
    context.duplicate_checker = DuplicateChecker(context.data_files_path)


@when('I check for duplicate records')
def step_when_check_duplicates(context):
    # First check if file exists before attempting duplicate check
    if not os.path.exists(context.file_path):
        assert False, f"File not found: {context.file_path}"
    
    # Validate that file has correct data format
    try:
        import pandas as pd
        df = pd.read_csv(context.file_path)
        if df.empty:
            assert False, f"File '{context.filename}' is empty - invalid data format"
        if len(df.columns) == 0:
            assert False, f"File '{context.filename}' has no columns - invalid data format"
        # Check for required data types
        if df.dtypes.isnull().any():
            assert False, f"File '{context.filename}' contains invalid data types - invalid data format"
    except Exception as e:
        assert False, f"Invalid data format in file '{context.filename}': {e}"
    
    try:
        context.duplicate_result = context.duplicate_checker.check_duplicates(context.filename)
        print(f"✅ Duplicate check completed for file: {context.filename}")
    except FileNotFoundError as e:
        print(f"❌ File not found: {e}")
        assert False, f"File not found during duplicate check: {e}"
    except Exception as e:
        print(f"❌ Duplicate check failed: {e}")
        assert False, f"Duplicate check operation failed: {e}"


@when('I combine the duplicate records')
def step_when_combine_duplicates(context):
    context.combined_result = context.duplicate_checker.combine_duplicates(
        context.duplicate_file, 
        context.combine_columns
    )


@when('I try to check for duplicate records')
def step_when_try_check_duplicates(context):
    try:
        context.duplicate_result = context.duplicate_checker.check_duplicates(context.filename)
    except FileNotFoundError:
        context.file_not_found = True


@then('no duplicate records should be found')
def step_then_no_duplicates(context):
    if not hasattr(context, 'duplicate_result'):
        assert False, "No duplicate check result available. Ensure duplicate check was performed."
    
    has_duplicates = context.duplicate_result.get('has_duplicates', False)
    duplicate_count = context.duplicate_result.get('duplicate_count', 0)
    
    if has_duplicates:
        assert False, f"Duplicate records were found when none were expected. Found {duplicate_count} duplicate records."
    
    print("✅ No duplicate records found - data is clean")


@then('the message "{message}" should be displayed')
def step_then_message_displayed(context, message):
    assert message in context.duplicate_result['message'], f"Expected message containing '{message}', got '{context.duplicate_result['message']}'"


@then('duplicate records should be identified')
def step_then_duplicates_identified(context):
    if not hasattr(context, 'duplicate_result'):
        assert False, "No duplicate check result available. Ensure duplicate check was performed."
    
    has_duplicates = context.duplicate_result.get('has_duplicates', False)
    duplicate_count = context.duplicate_result.get('duplicate_count', 0)
    
    if not has_duplicates:
        assert False, f"No duplicate records were identified when duplicates were expected. Checked {duplicate_count} records. This indicates a data validation failure - the test expected to find duplicates but none were found."
    
    # Additional validation to ensure duplicates are actually meaningful
    if duplicate_count <= 0:
        assert False, f"Invalid duplicate count: {duplicate_count}. Expected positive number of duplicates."
    
    print(f"✅ Duplicate records identified: {duplicate_count} duplicates found")


@then('the duplicate records should be saved to "{filename}"')
def step_then_duplicates_saved(context, filename):
    assert os.path.exists(os.path.join('./data_files/output/', filename)), f"Duplicate records file '{filename}' was not created"


@then('the duplicate records should be displayed in the console')
def step_then_duplicates_displayed(context):
    assert context.duplicate_result['duplicate_count'] > 0, "No duplicate records were displayed"


@then('the records should be grouped by the specified columns')
def step_then_records_grouped(context):
    success = context.combined_result.get('success', False)
    if not success:
        error_msg = context.combined_result.get('error_message', 'Unknown error during grouping')
        assert False, f"Records were not successfully grouped by specified columns. Error: {error_msg}"
    print(f"✅ Records grouped successfully by columns: {context.combine_columns}")


@then('the combined data should be displayed')
def step_then_combined_data_displayed(context):
    assert context.combined_result['data'] is not None, "Combined data was not displayed"


@then('an appropriate error message should be displayed')
def step_then_error_message_displayed(context):
    assert context.file_not_found, "Expected file not found error was not raised"
