import requests
import pandas as pd
import os
from typing import Dict, Any


class APIValidator:
    """Handles API validation operations for data validation testing."""
    
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'DataValidation/1.0',
            'Accept': 'application/json'
        })
    
    def send_get_request(self, endpoint: str) -> requests.Response:
        """
        Send a GET request to the specified endpoint.
        
        Args:
            endpoint (str): The API endpoint URL
            
        Returns:
            requests.Response: The response object
        """
        try:
            response = self.session.get(endpoint, timeout=30)
            return response
        except requests.exceptions.RequestException as e:
            raise Exception(f"Failed to send GET request to {endpoint}: {str(e)}")
    
    def convert_json_to_csv(self, json_data: Dict[Any, Any], output_path: str = './data_files/output/api-to-csv.csv') -> str:
        """
        Convert JSON response data to CSV format.
        
        Args:
            json_data (Dict): JSON data from API response
            output_path (str): Path to save the CSV file
            
        Returns:
            str: Path to the created CSV file
        """
        try:
            # Ensure output directory exists
            os.makedirs(os.path.dirname(output_path), exist_ok=True)
            
            # Handle different JSON structures
            if 'data' in json_data and isinstance(json_data['data'], list):
                # Extract the data array
                df = pd.DataFrame(json_data['data'])
            elif isinstance(json_data, list):
                # Direct list of records
                df = pd.DataFrame(json_data)
            else:
                # Convert the entire JSON to DataFrame
                df = pd.json_normalize(json_data)
            
            # Save to CSV
            df.to_csv(output_path, index=False)
            
            return output_path
        except Exception as e:
            raise Exception(f"Failed to convert JSON to CSV: {str(e)}")
    
    def validate_api_response_structure(self, json_data: Dict[Any, Any], required_fields: list = None) -> bool:
        """
        Validate that the API response has the expected structure.
        
        Args:
            json_data (Dict): JSON data from API response
            required_fields (list): List of required field names
            
        Returns:
            bool: True if structure is valid, False otherwise
        """
        if not isinstance(json_data, dict):
            return False
        
        if required_fields:
            for field in required_fields:
                if field not in json_data:
                    return False
        
        return True
    
    def extract_data_from_response(self, json_data: Dict[Any, Any], data_key: str = 'data') -> list:
        """
        Extract data array from API response.
        
        Args:
            json_data (Dict): JSON data from API response
            data_key (str): Key containing the data array
            
        Returns:
            list: Extracted data array
        """
        if data_key in json_data and isinstance(json_data[data_key], list):
            return json_data[data_key]
        return []
