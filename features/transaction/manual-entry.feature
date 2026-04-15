@mvp @transaction @P1 @manual-entry
Feature: Manual Transaction Entry
  As a user
  I want to manually add a transaction for cash purchases or missed notifications
  So that my daily budget remains accurate even when auto-capture doesn't cover everything

  # Design Reference: "Add Transaction" screen (title: "Add Transaction")
  # PRD: FR-50, FR-51, FR-52 | MVP: Feature 6

  # --- UI Content Verification ---

  @positive @smoke
  Scenario: Add Transaction form displays correct content
    Given I am on the "Home Dashboard" screen
    When I tap the floating action button "+"
    Then I should see the "Add Transaction" screen
    And I should see the heading "Add Transaction"
    And I should see an "Amount" input field with "Rp" prefix
    And I should see a "Merchant / Description" input field (optional)
    And I should see a "Date" field defaulting to today
    And I should see a "Category" field (optional)
    And I should see the "Save Transaction" button
    And I should see the text "Your data is secured with AES-256 encryption"

  # --- Positive Flows ---

  @positive @smoke
  Scenario: Submit a valid manual transaction with amount only
    Given I am on the "Add Transaction" screen
    When I enter "50000" in the "Amount" field
    And I tap the "Save Transaction" button
    Then the transaction should be saved with source "manual" and status "verified"
    And the dashboard should update immediately
    And the total spent today should increase by Rp 50.000
    And the remaining balance should decrease by Rp 50.000

  @positive
  Scenario: Submit a manual transaction with all fields
    Given I am on the "Add Transaction" screen
    When I enter "75000" in the "Amount" field
    And I enter "Lunch at Warung" in the "Merchant / Description" field
    And I select today's date in the "Date" field
    And I tap the "Save Transaction" button
    Then the transaction should be saved with:
      | Field       | Value            |
      | amount      | 75000            |
      | merchant    | Lunch at Warung  |
      | source      | manual           |
      | status      | verified         |
    And the dashboard should update immediately

  @positive
  Scenario: Manual entry form clears after successful submission
    Given I am on the "Add Transaction" screen
    When I enter "25000" in the "Amount" field
    And I enter "Coffee" in the "Merchant / Description" field
    And I tap the "Save Transaction" button
    Then the transaction should be saved
    And the "Amount" field should be empty
    And the "Merchant / Description" field should be empty
    And the "Date" field should reset to today
    And the form should be ready for another entry

  @positive
  Scenario: Undo snackbar appears after submission
    Given I am on the "Add Transaction" screen
    When I submit a valid manual transaction
    Then an undo snackbar should appear
    And the snackbar should be visible for 5 seconds
    And the snackbar should contain an "Undo" action

  @positive
  Scenario: Undo reverses the manual transaction
    Given I submitted a manual transaction of Rp 50.000
    And the undo snackbar is visible
    When I tap "Undo" on the snackbar
    Then the transaction should be removed
    And the total spent and remaining balance should revert to previous values

  @positive
  Scenario: Undo snackbar disappears after 5 seconds
    Given I submitted a manual transaction
    And the undo snackbar is visible
    When 5 seconds pass
    Then the undo snackbar should disappear
    And the transaction should be permanently saved

  # --- Date Picker ---

  @positive
  Scenario: Date field defaults to today
    Given I am on the "Add Transaction" screen
    Then the "Date" field should show today's date

  @positive
  Scenario: User can select a different date via date picker
    Given I am on the "Add Transaction" screen
    When I tap the "Date" field
    Then a date picker should appear
    When I select yesterday's date
    Then the "Date" field should show yesterday's date

  # --- Validation ---

  @negative @validation @smoke
  Scenario: Amount field rejects zero
    Given I am on the "Add Transaction" screen
    When I enter "0" in the "Amount" field
    And I tap the "Save Transaction" button
    Then I should see the error message "Please enter an amount greater than 0"
    And the transaction should not be saved

  @negative @validation
  Scenario: Amount field rejects negative number
    Given I am on the "Add Transaction" screen
    When I enter "-10000" in the "Amount" field
    And I tap the "Save Transaction" button
    Then I should see the error message "Please enter an amount greater than 0"

  @negative @validation
  Scenario: Amount field is required
    Given I am on the "Add Transaction" screen
    When I leave the "Amount" field empty
    And I tap the "Save Transaction" button
    Then I should see the error message "Please enter an amount greater than 0"
    And the transaction should not be saved

  @negative @validation
  Scenario: Amount field rejects non-numeric input
    Given I am on the "Add Transaction" screen
    When I try to enter "abc" in the "Amount" field
    Then the field should not accept alphabetic characters

  @negative @validation
  Scenario: Amount field rejects special characters
    Given I am on the "Add Transaction" screen
    When I try to enter "!@#$" in the "Amount" field
    Then the field should not accept special characters

  # --- Boundary ---

  @positive @boundary
  Scenario: Minimum valid amount
    Given I am on the "Add Transaction" screen
    When I enter "1" in the "Amount" field
    And I tap the "Save Transaction" button
    Then the transaction should be saved with amount Rp 1

  @positive @boundary
  Scenario: Large amount with IDR formatting
    Given I am on the "Add Transaction" screen
    When I enter "10000000" in the "Amount" field
    Then the field should display "Rp 10.000.000"
    And the "Save Transaction" button should be enabled

  # --- Navigation ---

  @positive @navigation
  Scenario: Navigate back from Add Transaction without saving
    Given I am on the "Add Transaction" screen
    And I have entered "25000" in the "Amount" field
    When I tap the back button
    Then I should return to the "Home Dashboard" screen
    And no transaction should be saved

  @positive @navigation
  Scenario: FAB on dashboard opens Add Transaction form
    Given I am on the "Home Dashboard" screen
    When I tap the floating action button "+"
    Then I should be navigated to the "Add Transaction" screen
