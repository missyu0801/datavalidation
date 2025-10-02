Feature: API to Database Data Validation
  As a QA Engineer
  I want to validate that API data matches database data
  So that I can ensure data consistency between systems

  Background:
    Given I have access to the API endpoint "https://jsonplaceholder.typicode.com/users"
    And I have database data in CSV format

  Scenario: Validate API response matches database data
    When I send a GET request to the API endpoint
    Then the response status should be 200
    And I convert the JSON response to CSV format
    And I generate mock API data that partially matches the database
    And I compare the API data with database data
    Then the data should match between API and database
    And any unmatched data should be saved to a separate CSV file


  Scenario: Handle API request failure
    When I send a GET request to an invalid API endpoint
    Then the response status should not be 200
    And an error message should be displayed

  Scenario: Validate API data structure
    When I send a GET request to the API endpoint
    Then the response should contain valid JSON data
    And the data should have the expected structure
    And all required fields should be present
