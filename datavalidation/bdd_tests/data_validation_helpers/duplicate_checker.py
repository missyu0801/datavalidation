import pandas as pd
import os
from typing import Dict, Any, List


class DuplicateChecker:
    """Handles duplicate data validation operations."""
    
    def __init__(self, data_files_path: str = './data_files/files/'):
        self.data_files_path = data_files_path
        self.output_path = './data_files/output/'
        
        # Ensure output directory exists
        os.makedirs(self.output_path, exist_ok=True)
    
    def check_duplicates(self, filename: str, key_column: str = 'DIM_PARK_KEY') -> Dict[str, Any]:
        """
        Check for duplicate records in a CSV file by a specific key column.
        
        Args:
            filename (str): Name of the CSV file to check
            key_column (str): Column to check for duplicates (default: 'DIM_PARK_KEY')
            
        Returns:
            Dict: Result containing duplicate information
        """
        file_path = os.path.join(self.data_files_path, filename)
        
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"File {file_path} not found")
        
        try:
            # Read the CSV file
            df = pd.read_csv(file_path)
            
            # Check for duplicates by the specified key column
            duplicates = df.duplicated(subset=[key_column], keep=False)
            
            # Set display options
            pd.set_option('display.max_columns', None)
            pd.set_option('display.max_rows', None)
            
            # Filter duplicate rows
            duplicate_df = df[duplicates]
            
            result = {
                'has_duplicates': duplicates.any(),
                'duplicate_count': len(duplicate_df),
                'total_records': len(df),
                'duplicate_data': duplicate_df
            }
            
            if duplicates.any():
                # Save duplicates to CSV
                output_file = os.path.join(self.output_path, 'duplicates.csv')
                duplicate_df.to_csv(output_file, index=False)
                result['duplicate_file'] = output_file
                result['message'] = f"TABLE HAS DUPLICATES: {len(duplicate_df)} duplicate records found by {key_column}"
            else:
                result['message'] = f"No duplicate data found by {key_column}."
            
            return result
            
        except Exception as e:
            raise Exception(f"Error checking duplicates in {filename}: {str(e)}")
    
    def combine_duplicates(self, duplicate_file: str, columns: List[str]) -> Dict[str, Any]:
        """
        Combine duplicate records by specified columns.
        
        Args:
            duplicate_file (str): Name of the file containing duplicates
            columns (List[str]): Columns to group by
            
        Returns:
            Dict: Result of the combination operation
        """
        file_path = os.path.join(self.output_path, duplicate_file)
        
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"Duplicate file {file_path} not found")
        
        try:
            # Read the duplicate file
            df = pd.read_csv(file_path)
            
            # Check if all specified columns exist
            missing_columns = [col for col in columns if col not in df.columns]
            if missing_columns:
                raise ValueError(f"Columns not found in data: {missing_columns}")
            
            # Combine rows by specified columns
            combined_df = df.groupby(columns).sum().reset_index()
            
            result = {
                'success': True,
                'original_count': len(df),
                'combined_count': len(combined_df),
                'data': combined_df,
                'columns_used': columns
            }
            
            return result
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e),
                'data': None
            }
    
    def validate_data_integrity(self, filename: str) -> Dict[str, Any]:
        """
        Validate data integrity of a CSV file.
        
        Args:
            filename (str): Name of the CSV file to validate
            
        Returns:
            Dict: Validation results
        """
        file_path = os.path.join(self.data_files_path, filename)
        
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"File {file_path} not found")
        
        try:
            df = pd.read_csv(file_path)
            
            result = {
                'file_exists': True,
                'total_rows': len(df),
                'total_columns': len(df.columns),
                'has_nulls': df.isnull().any().any(),
                'null_counts': df.isnull().sum().to_dict(),
                'column_names': df.columns.tolist(),
                'data_types': df.dtypes.to_dict()
            }
            
            return result
            
        except Exception as e:
            return {
                'file_exists': False,
                'error': str(e)
            }
