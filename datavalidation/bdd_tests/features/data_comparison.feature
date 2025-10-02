Feature: Data Comparison Between Tables
  As a QA Engineer
  I want to compare data between two database tables
  So that I can identify matching and missing data

  Background:
    Given I have two CSV files with database records
    And the files are located in the data_files/files directory

  Scenario: Compare source and target databases to find matching data
    Given I have source database data in "source_database.csv"
    And I have target database data in "target_database.csv"
    And both tables have a common column "KEY_DATE"
    When I merge the tables on the common column
    And I filter data where KEY_DATE is greater than or equal to "1/01/2023"
    Then matching data should be identified
    And the matching data should be saved to "matching_data.csv"
    And the count of matching records should be displayed

  Scenario: Find missing data between source and target databases
    Given I have source database data in "source_database.csv"
    And I have target database data in "target_database.csv"
    And both tables have a common column "DIM_PARK_KEY"
    When I compare the tables to find missing data
    Then missing data from source database should be identified
    And the missing data should be saved to "missing_data.csv"
    And the count of missing records should be displayed

  Scenario: Check for duplicate records in source database
    Given I have source database data in "source_database.csv"
    When I check for duplicate records in the source database
    Then duplicate records in source database should be identified
    And the count of duplicate records should be displayed

  Scenario: Handle tables with different date formats
    Given I have two CSV files with database records
    And the files are located in the data_files/files directory
    Given I have source database with date format "1/01/2023"
    And I have target database with date format "2019-03-31"
    When I compare the tables
    Then the date formats should be normalized
    And the comparison should work correctly

  Scenario: Validate data integrity after comparison
    Given I have completed a data comparison
    When I verify the output files
    Then the matching_data.csv should contain valid data
    And the missing_data.csv should contain valid data
    And no data should be lost during the comparison process
