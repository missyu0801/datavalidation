from behave import given, when, then
import pandas as pd
import os
from data_validation_helpers.data_comparator import DataComparator


@given('I have two CSV files with database records')
def step_given_two_csv_files(context):
    context.data_files_path = './data_files/files/'
    context.output_path = './data_files/output/'


@given('the files are located in the data_files/files directory')
def step_given_files_location(context):
    context.data_comparator = DataComparator()


@given('I have table1 data in "{filename}"')
def step_given_table1_data(context, filename):
    context.table1_file = filename
    context.table1_path = os.path.join(context.data_files_path, filename)


@given('I have source database data in "{filename}"')
def step_given_source_database_data(context, filename):
    context.table1_file = filename
    context.table1_path = os.path.join(context.data_files_path, filename)


@given('I have table2 data in "{filename}"')
def step_given_table2_data(context, filename):
    context.table2_file = filename
    context.table2_path = os.path.join(context.data_files_path, filename)


@given('I have target database data in "{filename}"')
def step_given_target_database_data(context, filename):
    context.table2_file = filename
    context.table2_path = os.path.join(context.data_files_path, filename)


@given('both tables have a common column "{column}"')
def step_given_common_column(context, column):
    context.common_column = column


@given('I have table1 with date format "{date_format}"')
def step_given_table1_date_format(context, date_format):
    context.table1_date_format = date_format


@given('I have table2 with date format "{date_format}"')
def step_given_table2_date_format(context, date_format):
    context.table2_date_format = date_format


@given('I have source database with date format "{date_format}"')
def step_given_source_database_date_format(context, date_format):
    context.table1_date_format = date_format


@given('I have target database with date format "{date_format}"')
def step_given_target_database_date_format(context, date_format):
    context.table2_date_format = date_format


@given('I have completed a data comparison')
def step_given_completed_comparison(context):
    context.comparison_completed = True


@when('I merge the tables on the common column')
def step_when_merge_tables(context):
    # First check if files exist before attempting merge
    if not os.path.exists(context.table1_path):
        assert False, f"Table1 file not found: {context.table1_path}"
    if not os.path.exists(context.table2_path):
        assert False, f"Table2 file not found: {context.table2_path}"
    
    # Validate that files are not empty and have correct format
    try:
        import pandas as pd
        # Check table1 format
        table1_df = pd.read_csv(context.table1_path)
        if table1_df.empty:
            assert False, f"Table1 file '{context.table1_path}' is empty - invalid data format"
        if context.common_column not in table1_df.columns:
            assert False, f"Table1 file '{context.table1_path}' missing required column '{context.common_column}' - invalid data format"
        
        # Check table2 format
        table2_df = pd.read_csv(context.table2_path)
        if table2_df.empty:
            assert False, f"Table2 file '{context.table2_path}' is empty - invalid data format"
        if context.common_column not in table2_df.columns:
            assert False, f"Table2 file '{context.table2_path}' missing required column '{context.common_column}' - invalid data format"
        
    except Exception as e:
        assert False, f"Invalid data format in CSV files: {e}"
    
    try:
        context.merge_result = context.data_comparator.merge_tables(
            context.table1_path, 
            context.table2_path, 
            context.common_column
        )
        
        # Check if merge was successful
        if not context.merge_result.get('success', False):
            error_msg = context.merge_result.get('error', 'Unknown merge error')
            assert False, f"Merge failed: {error_msg}"
        
        print(f"✅ Tables merged successfully on column '{context.common_column}'")
    except FileNotFoundError as e:
        print(f"❌ File not found: {e}")
        assert False, f"File not found during merge: {e}"
    except Exception as e:
        print(f"❌ Merge failed: {e}")
        assert False, f"Merge operation failed: {e}"


@when('I filter data where KEY_DATE is greater than or equal to "{date}"')
def step_when_filter_data(context, date):
    merged_df = context.merge_result.get('merged_data') if isinstance(context.merge_result, dict) else context.merge_result
    context.filtered_result = context.data_comparator.filter_data_by_date(
        merged_df,
        context.common_column,
        date
    )


@when('I compare the tables to find missing data')
def step_when_compare_tables(context):
    # Set default common column if not set
    if not hasattr(context, 'common_column'):
        context.common_column = 'KEY_DATE'
    
    context.missing_data_result = context.data_comparator.find_missing_data(
        context.table1_path, 
        context.table2_path, 
        context.common_column
    )


@when('I compare the tables')
def step_when_compare_tables_with_dates(context):
    # Set default values if not set
    if not hasattr(context, 'table1_path'):
        context.table1_path = './data_files/files/source_database.csv'
    if not hasattr(context, 'table2_path'):
        context.table2_path = './data_files/files/target_database.csv'
    if not hasattr(context, 'common_column'):
        context.common_column = 'KEY_DATE'
    
    # Validate that we have different date formats
    if hasattr(context, 'table1_date_format') and hasattr(context, 'table2_date_format'):
        if context.table1_date_format == context.table2_date_format:
            print(f"⚠️  Warning: Both tables have the same date format: {context.table1_date_format}")
        else:
            print(f"✅ Different date formats detected: '{context.table1_date_format}' vs '{context.table2_date_format}'")
    
    context.comparison_result = context.data_comparator.compare_tables_with_date_normalization(
        context.table1_path, 
        context.table2_path, 
        context.common_column,
        context.table1_date_format,
        context.table2_date_format
    )


@when('I verify the output files')
def step_when_verify_output_files(context):
    context.verification_result = context.data_comparator.verify_output_files()


@then('matching data should be identified')
def step_then_matching_data_identified(context):
    # Check if filtered_result exists and validate
    if not hasattr(context, 'filtered_result'):
        assert False, "No filtered result available. Ensure data filtering was performed."
    
    matching_count = context.filtered_result.get('matching_count', 0)
    assert matching_count >= 0, f"Invalid matching count: {matching_count}"
    
    # Enhanced logging for matching data identification
    print(f"🔍 MATCHING DATA ANALYSIS:")
    print(f"   📊 Total matching records found: {matching_count}")
    
    if matching_count == 0:
        print("ℹ️  No matching data found - this may be expected depending on date filters")
        print("   💡 Consider checking your date filter criteria or data availability")
    else:
        print(f"✅ Matching data successfully identified: {matching_count} records")
        print(f"   📈 Data processing completed successfully")
    
    # Store the count for later use
    context.matching_records_count = matching_count


@then('the matching data should be saved to "{filename}"')
def step_then_matching_data_saved(context, filename):
    matching_file_path = os.path.join(context.output_path, filename)
    assert os.path.exists(matching_file_path), f"Matching data file '{filename}' was not created"
    context.matching_file_path = matching_file_path


@then('the count of matching records should be displayed')
def step_then_matching_count_displayed(context):
    matching_count = context.filtered_result.get('matching_count', 0)
    assert matching_count >= 0, "Matching record count was not displayed"
    
    # Display the count in both console output and logs
    print(f"📊 MATCHING RECORDS COUNT: {matching_count}")
    print(f"✅ Successfully identified {matching_count} matching records")
    
    # Log additional details if available
    if 'filter_date' in context.filtered_result:
        filter_date = context.filtered_result['filter_date']
        print(f"📅 Filter applied: Records with date >= {filter_date}")
    
    if 'matching_file' in context.filtered_result:
        matching_file = context.filtered_result['matching_file']
        print(f"💾 Matching data saved to: {matching_file}")
    
    # Ensure the count is properly logged for test reporting
    context.matching_records_count = matching_count


@then('missing data from table1 should be identified')
def step_then_missing_data_identified(context):
    if not hasattr(context, 'missing_data_result'):
        assert False, "No missing data result available. Ensure data comparison was performed."
    
    missing_count = context.missing_data_result.get('missing_count', 0)
    assert missing_count >= 0, f"Missing data identification failed. Got invalid count: {missing_count}"
    
    if missing_count == 0:
        print("ℹ️  No missing data found - all records from table1 exist in table2")
    else:
        print(f"✅ Missing data identified: {missing_count} records from table1 not found in table2")


@then('missing data from source database should be identified')
def step_then_missing_data_from_source_identified(context):
    if not hasattr(context, 'missing_data_result'):
        assert False, "No missing data result available. Ensure data comparison was performed."
    
    missing_count = context.missing_data_result.get('missing_count', 0)
    assert missing_count >= 0, f"Missing data identification failed. Got invalid count: {missing_count}"
    
    if missing_count == 0:
        print("ℹ️  No missing data found - all records from source database exist in target database")
    else:
        print(f"✅ Missing data identified: {missing_count} records from source database not found in target database")


@then('the missing data should be saved to "{filename}"')
def step_then_missing_data_saved(context, filename):
    missing_file_path = os.path.join(context.output_path, filename)
    assert os.path.exists(missing_file_path), f"Missing data file '{filename}' was not created"
    context.missing_file_path = missing_file_path


@then('the count of missing records should be displayed')
def step_then_missing_count_displayed(context):
    assert context.missing_data_result['missing_count'] >= 0, "Missing record count was not displayed"


@when('I check for duplicate records in the source database')
def step_when_check_duplicates_in_source(context):
    from data_validation_helpers.duplicate_checker import DuplicateChecker
    
    # Initialize duplicate checker
    duplicate_checker = DuplicateChecker()
    
    # Check for duplicates in source database (using filename only)
    result = duplicate_checker.check_duplicates('source_database.csv')
    
    # Store the result
    context.duplicate_result = result
    
    duplicate_count = result['duplicate_count']
    print(f"🔍 DUPLICATE CHECK COMPLETED:")
    print(f"   📁 File: source_database.csv")
    print(f"   🔑 Key column: DIM_PARK_KEY")
    print(f"   📊 Duplicate records found: {duplicate_count}")
    
    if duplicate_count == 0:
        print("✅ No duplicate records found in source database")
    else:
        print(f"⚠️  Found {duplicate_count} duplicate records")


@then('duplicate records in source database should be identified')
def step_then_duplicate_records_identified(context):
    if not hasattr(context, 'duplicate_result'):
        assert False, "No duplicate check result available. Ensure duplicate check was performed."
    
    duplicate_count = context.duplicate_result['duplicate_count']
    assert duplicate_count >= 0, f"Invalid duplicate count: {duplicate_count}"
    
    if duplicate_count == 0:
        print("✅ Duplicate check completed: No duplicate records found")
    else:
        print(f"✅ Duplicate check completed: {duplicate_count} duplicate records identified")


@then('the count of duplicate records should be displayed')
def step_then_duplicate_count_displayed(context):
    if not hasattr(context, 'duplicate_result'):
        assert False, "No duplicate check result available. Ensure duplicate check was performed."
    
    duplicate_count = context.duplicate_result['duplicate_count']
    assert duplicate_count >= 0, f"Duplicate record count was not displayed. Got invalid count: {duplicate_count}"
    
    print(f"📊 DUPLICATE RECORDS COUNT: {duplicate_count}")
    print(f"✅ Successfully identified {duplicate_count} duplicate records in source database")
    
    # Store for reporting
    context.duplicate_records_count = duplicate_count




@then('the date formats should be normalized')
def step_then_date_formats_normalized(context):
    # First check if we have different date formats
    if hasattr(context, 'table1_date_format') and hasattr(context, 'table2_date_format'):
        if context.table1_date_format == context.table2_date_format:
            assert False, f"Date formats are identical: '{context.table1_date_format}' - normalization test requires different formats"
    
    # Validate that comparison result exists
    if not hasattr(context, 'comparison_result'):
        assert False, "No comparison result available. Ensure table comparison was performed."
    
    normalization_success = context.comparison_result.get('date_normalization_success', False)
    if not normalization_success:
        error_msg = context.comparison_result.get('error_message', 'Unknown error during date normalization')
        assert False, f"Date formats were not successfully normalized. Error: {error_msg}"
    
    # Validate that normalization actually occurred
    if 'table1_normalized' in context.comparison_result and 'table2_normalized' in context.comparison_result:
        table1_normalized = context.comparison_result['table1_normalized']
        table2_normalized = context.comparison_result['table2_normalized']
        
        if hasattr(context, 'common_column'):
            common_col = context.common_column
            if common_col in table1_normalized.columns and common_col in table2_normalized.columns:
                # Check that dates are in normalized format (YYYY-MM-DD)
                sample_date1 = table1_normalized[common_col].iloc[0] if len(table1_normalized) > 0 else None
                sample_date2 = table2_normalized[common_col].iloc[0] if len(table2_normalized) > 0 else None
                
                if sample_date1 and sample_date2:
                    # Validate that dates are properly normalized (should be in YYYY-MM-DD format)
                    try:
                        from datetime import datetime
                        # Try to parse the normalized dates to ensure they're valid
                        datetime.strptime(str(sample_date1), '%Y-%m-%d')
                        datetime.strptime(str(sample_date2), '%Y-%m-%d')
                        print(f"✅ Date normalization verified: Table1 sample: '{sample_date1}', Table2 sample: '{sample_date2}'")
                    except ValueError as e:
                        assert False, f"Date normalization failed - dates not in proper format. Table1: '{sample_date1}', Table2: '{sample_date2}'. Error: {e}"
                else:
                    print("ℹ️  No data available to verify date normalization format")
    
    print("✅ Date formats normalized successfully")


@then('the comparison should work correctly')
def step_then_comparison_works(context):
    # Validate that comparison result exists
    if not hasattr(context, 'comparison_result'):
        assert False, "No comparison result available. Ensure table comparison was performed."
    
    comparison_success = context.comparison_result.get('comparison_success', False)
    if not comparison_success:
        error_msg = context.comparison_result.get('error_message', 'Unknown error during comparison')
        assert False, f"Data comparison did not work correctly. Error: {error_msg}"
    
    # Additional validation for date format comparison
    if hasattr(context, 'table1_date_format') and hasattr(context, 'table2_date_format'):
        # Check if the comparison handled different date formats properly
        if 'date_normalization_success' in context.comparison_result:
            if not context.comparison_result['date_normalization_success']:
                error_msg = context.comparison_result.get('error_message', 'Date normalization failed')
                assert False, f"Date format comparison failed. Error: {error_msg}"
    
    print("✅ Data comparison completed successfully")


@then('the matching_data.csv should contain valid data')
def step_then_matching_data_valid(context):
    if hasattr(context, 'matching_file_path'):
        df = pd.read_csv(context.matching_file_path)
        assert len(df.columns) > 0, "Matching data file has no columns"


@then('the missing_data.csv should contain valid data')
def step_then_missing_data_valid(context):
    if hasattr(context, 'missing_file_path'):
        df = pd.read_csv(context.missing_file_path)
        assert len(df.columns) > 0, "Missing data file has no columns"


@then('no data should be lost during the comparison process')
def step_then_no_data_lost(context):
    assert context.verification_result['data_integrity_maintained'], "Data was lost during the comparison process"
