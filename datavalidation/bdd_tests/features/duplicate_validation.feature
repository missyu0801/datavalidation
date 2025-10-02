Feature: Duplicate Data Validation
  As a QA Engineer
  I want to check for duplicate records in database tables
  So that I can ensure data integrity and quality

  Background:
    Given I have a CSV file with database records
    And the file is located in the data_files/files directory

  Scenario: Check for duplicate records in a clean dataset
    Given I have a CSV file "target_database.csv" with clean data
    When I check for duplicate records
    Then no duplicate records should be found
    And the message "No duplicate data found" should be displayed

  Scenario: Identify duplicate records in a dataset with duplicates
    Given I have a CSV file "test_with_duplicates.csv" with duplicate records
    When I check for duplicate records
    Then duplicate records should be identified
    And the duplicate records should be saved to "duplicates.csv"
    And the duplicate records should be displayed in the console

  Scenario: Combine duplicate records by specific columns
    Given I have duplicate records in "duplicates.csv"
    And I want to combine records by "DIM_PARK_KEY" and "GLOBAL_REVIEW_INDEX"
    When I combine the duplicate records
    Then the records should be grouped by the specified columns
    And the combined data should be displayed

  Scenario: Validate data file exists before processing
    Given I have a CSV file "nonexistent.csv" that does not exist
    When I try to check for duplicate records
    Then an appropriate error message should be displayed

  Scenario: Validate duplicate detection works with data containing duplicates
    Given I have a CSV file "test_with_duplicates.csv" with duplicate records
    When I check for duplicate records
    Then duplicate records should be identified
    And the duplicate records should be saved to "duplicates.csv"
    And the duplicate records should be displayed in the console
