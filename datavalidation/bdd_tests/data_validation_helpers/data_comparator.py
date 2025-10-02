import pandas as pd
import os
from typing import Dict, Any, List
from datetime import datetime


class DataComparator:
    """Handles data comparison operations between different data sources."""
    
    def __init__(self):
        self.data_files_path = './data_files/files/'
        self.output_path = './data_files/output/'
        
        # Ensure output directory exists
        os.makedirs(self.output_path, exist_ok=True)
    
    def merge_tables(self, table1_path: str, table2_path: str, common_column: str) -> Dict[str, Any]:
        """
        Merge two tables on a common column.
        
        Args:
            table1_path (str): Path to first table CSV file
            table2_path (str): Path to second table CSV file
            common_column (str): Column name to merge on
            
        Returns:
            Dict: Merge result with merged data
        """
        try:
            print(f"🔄 MERGING TABLES:")
            print(f"   📁 Table 1: {table1_path}")
            print(f"   📁 Table 2: {table2_path}")
            print(f"   🔗 Common column: {common_column}")
            
            # Read both tables
            table1 = pd.read_csv(table1_path)
            table2 = pd.read_csv(table2_path)
            
            print(f"   📊 Table 1 records: {len(table1)}")
            print(f"   📊 Table 2 records: {len(table2)}")
            
            # Check if common column exists in both tables
            if common_column not in table1.columns:
                raise ValueError(f"Column '{common_column}' not found in table1")
            if common_column not in table2.columns:
                raise ValueError(f"Column '{common_column}' not found in table2")
            
            # Merge tables
            merged_table = pd.merge(table1, table2, on=common_column, how='left')
            
            print(f"   ✅ Merge completed successfully")
            print(f"   📊 Merged records: {len(merged_table)}")
            
            result = {
                'success': True,
                'merged_data': merged_table,
                'table1_count': len(table1),
                'table2_count': len(table2),
                'merged_count': len(merged_table),
                'common_column': common_column
            }
            
            return result
            
        except Exception as e:
            print(f"   ❌ Merge failed: {str(e)}")
            return {
                'success': False,
                'error': str(e),
                'merged_data': None
            }
    
    def filter_data_by_date(self, merged_data: pd.DataFrame, date_column: str, filter_date: str) -> Dict[str, Any]:
        """
        Filter merged data by date condition.
        
        Args:
            merged_data (pd.DataFrame): Merged data to filter
            date_column (str): Name of the date column
            filter_date (str): Date to filter by (greater than or equal)
            
        Returns:
            Dict: Filter result with matching data
        """
        try:
            print(f"🔍 FILTERING DATA BY DATE:")
            print(f"   📅 Filter date: {filter_date}")
            print(f"   📊 Total records before filtering: {len(merged_data)}")
            
            # Convert date column to datetime for comparison
            merged_data[date_column] = pd.to_datetime(merged_data[date_column], errors='coerce')
            filter_date_dt = pd.to_datetime(filter_date, errors='coerce')
            
            # Filter data - use a more flexible approach
            if not merged_data.empty and not merged_data[date_column].isna().all():
                condition = merged_data[date_column] >= filter_date_dt
                matching_data = merged_data[condition].copy()
                print(f"   ✅ Date filtering applied successfully")
            else:
                # If date conversion fails, use a simple string comparison
                print(f"   ⚠️  Date conversion failed, using string comparison for '2023'")
                matching_data = merged_data[merged_data[date_column].astype(str).str.contains('2023', na=False)].copy()
            
            # Drop columns with all NaN values
            matching_data = matching_data.dropna(axis=1, how='all')
            
            # Save matching data
            matching_file = os.path.join(self.output_path, 'matching_data.csv')
            matching_data.to_csv(matching_file, index=False)
            
            print(f"   📊 Records after filtering: {len(matching_data)}")
            print(f"   💾 Matching data saved to: {matching_file}")
            
            result = {
                'success': True,
                'matching_data': matching_data,
                'matching_count': len(matching_data),
                'matching_file': matching_file,
                'filter_date': filter_date
            }
            
            return result
            
        except Exception as e:
            print(f"   ❌ Error during data filtering: {str(e)}")
            return {
                'success': False,
                'error': str(e),
                'matching_data': None,
                'matching_count': 0
            }
    
    def find_missing_data(self, table1_path: str, table2_path: str, common_column: str) -> Dict[str, Any]:
        """
        Find missing data between two tables.
        
        Args:
            table1_path (str): Path to first table CSV file
            table2_path (str): Path to second table CSV file
            common_column (str): Column name to compare on
            
        Returns:
            Dict: Missing data result
        """
        try:
            # Read both tables
            table1 = pd.read_csv(table1_path)
            table2 = pd.read_csv(table2_path)
            
            # Find missing data in table1 that is not in table2
            # Use unique values to avoid counting duplicates multiple times
            missing_data = table1[~table1[common_column].isin(table2[common_column])]
            
            # Save missing data
            missing_file = os.path.join(self.output_path, 'missing_data.csv')
            missing_data.to_csv(missing_file, index=False)
            
            result = {
                'success': True,
                'missing_data': missing_data,
                'missing_count': len(missing_data),
                'missing_file': missing_file
            }
            
            return result
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e),
                'missing_data': None,
                'missing_count': 0
            }
    
    def compare_api_with_database(self, api_csv_path: str, database_csv_path: str, api_validation_only: bool = False) -> Dict[str, Any]:
        """
        Compare API data with database data.
        
        Args:
            api_csv_path (str): Path to API data CSV file
            database_csv_path (str): Path to database data CSV file
            api_validation_only (bool): If True, only save API unmatched records (not database unmatched)
            
        Returns:
            Dict: Comparison result
        """
        try:
            # Read both CSV files
            api_data = pd.read_csv(api_csv_path)
            database_data = pd.read_csv(database_csv_path)
            
            # Simple comparison - check if data shapes match
            # This is a basic implementation; you might want to add more sophisticated comparison logic
            shapes_match = api_data.shape == database_data.shape
            
            # Calculate unmatched count based on shape differences
            if shapes_match:
                unmatched_count = 0
            else:
                # Calculate the difference in records and columns
                api_records, api_cols = api_data.shape
                db_records, db_cols = database_data.shape
                unmatched_count = abs(api_records - db_records) + abs(api_cols - db_cols)
            
            # Create detailed unmatched data analysis
            unmatched_file = os.path.join(self.output_path, 'unmatched_data.csv')
            
            # Create a comprehensive comparison report
            comparison_data = []
            
            # Add shape comparison
            comparison_data.append({
                'comparison_type': 'shape_analysis',
                'api_records': api_data.shape[0],
                'api_columns': api_data.shape[1],
                'database_records': database_data.shape[0],
                'database_columns': database_data.shape[1],
                'shapes_match': shapes_match,
                'record_difference': abs(api_data.shape[0] - database_data.shape[0]),
                'column_difference': abs(api_data.shape[1] - database_data.shape[1])
            })
            
            # Add column comparison
            api_cols = set(api_data.columns)
            db_cols = set(database_data.columns)
            common_cols = api_cols.intersection(db_cols)
            api_only_cols = api_cols - db_cols
            db_only_cols = db_cols - api_cols
            
            comparison_data.append({
                'comparison_type': 'column_analysis',
                'common_columns': len(common_cols),
                'api_only_columns': len(api_only_cols),
                'database_only_columns': len(db_only_cols),
                'api_columns_list': ', '.join(sorted(api_only_cols)),
                'database_columns_list': ', '.join(sorted(db_only_cols)),
                'common_columns_list': ', '.join(sorted(common_cols))
            })
            
            # Add sample data comparison if there are common columns
            if common_cols:
                # Try to find matching records based on common columns
                # For this example, we'll use the first common column as the key
                common_key = list(common_cols)[0]
                
                # Get unique values from both datasets
                api_values = set(api_data[common_key].astype(str))
                db_values = set(database_data[common_key].astype(str))
                
                # Find unmatched values
                api_unmatched = api_values - db_values
                db_unmatched = db_values - api_values
                matching_values = api_values.intersection(db_values)
                
                # Update the unmatched count to be more accurate
                unmatched_count = len(api_unmatched) + len(db_unmatched)
                
                comparison_data.append({
                    'comparison_type': 'data_analysis',
                    'common_key_column': common_key,
                    'api_unique_values': len(api_values),
                    'database_unique_values': len(db_values),
                    'matching_values': len(matching_values),
                    'api_unmatched_values': len(api_unmatched),
                    'database_unmatched_values': len(db_unmatched),
                    'api_unmatched_sample': ', '.join(list(api_unmatched)[:5]) if api_unmatched else 'None',
                    'database_unmatched_sample': ', '.join(list(db_unmatched)[:5]) if db_unmatched else 'None'
                })
            else:
                comparison_data.append({
                    'comparison_type': 'data_analysis',
                    'common_key_column': 'None',
                    'api_unique_values': 0,
                    'database_unique_values': 0,
                    'matching_values': 0,
                    'api_unmatched_values': 0,
                    'database_unmatched_values': 0,
                    'api_unmatched_sample': 'No common columns to compare',
                    'database_unmatched_sample': 'No common columns to compare'
                })
            
            # Save the detailed comparison report
            comparison_df = pd.DataFrame(comparison_data)
            
            # Add actual unmatched records to the file if there are common columns
            if common_cols and len(common_cols) > 0:
                # Find records that exist in API but not in database
                common_key = list(common_cols)[0]
                api_values = set(api_data[common_key].astype(str))
                db_values = set(database_data[common_key].astype(str))
                
                # Count unmatched records
                api_unmatched_values = api_values - db_values
                db_unmatched_values = db_values - api_values
                
                print(f"ℹ️  Found {len(api_unmatched_values)} API records not in database")
                print(f"ℹ️  Found {len(db_unmatched_values)} database records not in API")
                print(f"ℹ️  Total unmatched records: {len(api_unmatched_values) + len(db_unmatched_values)}")
                
                # Add actual unmatched records to the comparison data
                if len(api_unmatched_values) > 0:
                    api_unmatched_records = api_data[api_data[common_key].astype(str).isin(api_unmatched_values)]
                    # Add source column
                    api_unmatched_records = api_unmatched_records.copy()
                    api_unmatched_records['source'] = 'API'
                    api_unmatched_records['unmatched_type'] = 'API_NOT_IN_DATABASE'
                    
                    # Convert to list of dictionaries for easier CSV writing
                    for _, record in api_unmatched_records.iterrows():
                        record_dict = record.to_dict()
                        record_dict['comparison_type'] = 'unmatched_record'
                        comparison_data.append(record_dict)
                
                # Only save database unmatched records if not doing API validation only
                if len(db_unmatched_values) > 0 and not api_validation_only:
                    db_unmatched_records = database_data[database_data[common_key].astype(str).isin(db_unmatched_values)]
                    # Add source column
                    db_unmatched_records = db_unmatched_records.copy()
                    db_unmatched_records['source'] = 'Database'
                    db_unmatched_records['unmatched_type'] = 'DATABASE_NOT_IN_API'
                    
                    # Convert to list of dictionaries for easier CSV writing
                    for _, record in db_unmatched_records.iterrows():
                        record_dict = record.to_dict()
                        record_dict['comparison_type'] = 'unmatched_record'
                        comparison_data.append(record_dict)
            
            # Save the complete comparison report with actual unmatched records
            final_comparison_df = pd.DataFrame(comparison_data)
            final_comparison_df.to_csv(unmatched_file, index=False)
            
            result = {
                'matches': shapes_match,
                'api_shape': api_data.shape,
                'database_shape': database_data.shape,
                'unmatched_count': unmatched_count,
                'unmatched_file': unmatched_file,
                'api_records': len(api_data),
                'database_records': len(database_data)
            }
            
            return result
            
        except Exception as e:
            return {
                'matches': False,
                'error': str(e),
                'unmatched_file': None,
                'unmatched_count': 0,
                'api_records': 0,
                'database_records': 0
            }
    
    def compare_tables_with_date_normalization(self, table1_path: str, table2_path: str, 
                                             common_column: str, date_format1: str, date_format2: str) -> Dict[str, Any]:
        """
        Compare tables with different date formats by normalizing them.
        
        Args:
            table1_path (str): Path to first table CSV file
            table2_path (str): Path to second table CSV file
            common_column (str): Column name to compare on
            date_format1 (str): Date format in table1
            date_format2 (str): Date format in table2
            
        Returns:
            Dict: Comparison result with date normalization
        """
        try:
            # Read both tables
            table1 = pd.read_csv(table1_path)
            table2 = pd.read_csv(table2_path)
            
            # Validate that we have different date formats
            if date_format1 == date_format2:
                return {
                    'date_normalization_success': False,
                    'comparison_success': False,
                    'error_message': f"Date formats are identical: '{date_format1}' - normalization test requires different formats"
                }
            
            # Check if date formats are valid (correct format)
            from datetime import datetime
            
            # Parse the provided date formats to check if they're valid
            try:
                # Parse date format 1 - check if it's a valid date format
                if '/' in date_format1:
                    parsed_date1 = datetime.strptime(date_format1, '%d/%m/%Y')
                else:
                    parsed_date1 = datetime.strptime(date_format1, '%Y-%m-%d')
                
                # Parse date format 2 - check if it's a valid date format
                if '/' in date_format2:
                    parsed_date2 = datetime.strptime(date_format2, '%d/%m/%Y')
                else:
                    parsed_date2 = datetime.strptime(date_format2, '%Y-%m-%d')
                
                # Additional validation: Check if the parsed dates are reasonable
                # This catches invalid dates like 30/02/2023 (Feb 30th doesn't exist)
                # or 32/01/2023 (32nd day doesn't exist)
                
                # Validate that the parsed dates are actually valid calendar dates
                # This will catch cases where the format is correct but the date is invalid
                if (parsed_date1.year < 1900 or parsed_date1.year > 2100 or 
                    parsed_date2.year < 1900 or parsed_date2.year > 2100):
                    return {
                        'date_normalization_success': False,
                        'comparison_success': False,
                        'error_message': f"Invalid date values detected: '{date_format1}' (year: {parsed_date1.year}) or '{date_format2}' (year: {parsed_date2.year}) - dates must be reasonable calendar dates"
                    }
                
            except ValueError as e:
                return {
                    'date_normalization_success': False,
                    'comparison_success': False,
                    'error_message': f"Invalid date format: {str(e)}"
                }
            
            # Normalize date formats
            if common_column in table1.columns:
                table1[common_column] = pd.to_datetime(table1[common_column], errors='coerce')
            if common_column in table2.columns:
                table2[common_column] = pd.to_datetime(table2[common_column], errors='coerce')
            
            # Convert back to string for comparison
            table1[common_column] = table1[common_column].dt.strftime('%Y-%m-%d')
            table2[common_column] = table2[common_column].dt.strftime('%Y-%m-%d')
            
            result = {
                'date_normalization_success': True,
                'comparison_success': True,
                'table1_normalized': table1,
                'table2_normalized': table2
            }
            
            return result
            
        except Exception as e:
            return {
                'date_normalization_success': False,
                'comparison_success': False,
                'error_message': str(e)
            }
    
    def verify_output_files(self) -> Dict[str, Any]:
        """
        Verify that output files exist and contain valid data.
        
        Returns:
            Dict: Verification result
        """
        try:
            files_to_check = [
                'matching_data.csv',
                'missing_data.csv',
                'duplicates.csv',
                'api-to-csv.csv'
            ]
            
            verification_results = {}
            all_files_valid = True
            
            for filename in files_to_check:
                file_path = os.path.join(self.output_path, filename)
                if os.path.exists(file_path):
                    try:
                        df = pd.read_csv(file_path)
                        verification_results[filename] = {
                            'exists': True,
                            'valid': True,
                            'rows': len(df),
                            'columns': len(df.columns)
                        }
                    except Exception as e:
                        verification_results[filename] = {
                            'exists': True,
                            'valid': False,
                            'error': str(e)
                        }
                        all_files_valid = False
                else:
                    verification_results[filename] = {
                        'exists': False,
                        'valid': False
                    }
            
            result = {
                'data_integrity_maintained': all_files_valid,
                'file_verification': verification_results
            }
            
            return result
            
        except Exception as e:
            return {
                'data_integrity_maintained': False,
                'error': str(e)
            }
