@mvp @onboarding @P0 @budget
Feature: Set Daily Budget (Onboarding)
  As a new user
  I want to set my initial daily budget during onboarding
  So that the app can track my spending against a meaningful limit

  # Design Reference: "Set Daily Budget" screen
  # PRD: FR-05 | MVP: Feature 1

  Background:
    Given I am on the "Set Daily Budget" screen during onboarding

  # --- UI Content Verification ---

  @positive @smoke
  Scenario: Set Daily Budget screen displays correct content
    Then I should see the heading "Set Your Daily Budget"
    And I should see the text "How much do you want to spend per day?"
    And I should see a budget input field with "Rp" prefix
    And I should see the "Budget Tip" section
    And I should see the text "Users with a daily budget are 40% more likely to reach their monthly savings goal."
    And I should see the text "You can change this later in your profile settings."
    And I should see the "Continue" button

  # --- Positive Flows ---

  @positive @smoke
  Scenario: Enter a valid daily budget
    When I enter "200000" in the budget input field
    Then the field should display "Rp 200.000"
    And the "Continue" button should be enabled

  @positive
  Scenario: Submit valid budget and proceed to Monitor Apps
    When I enter "150000" in the budget input field
    And I tap the "Continue" button
    Then the daily budget should be saved as Rp 150.000
    And I should be navigated to the "Monitor Apps" screen

  @positive
  Scenario Outline: Valid budget amounts are accepted
    When I enter "<amount>" in the budget input field
    And I tap the "Continue" button
    Then the daily budget should be saved successfully

    Examples:
      | amount    |
      | 1         |
      | 50000     |
      | 200000    |
      | 1000000   |
      | 10000000  |

  # --- Validation & Negative Flows ---

  @negative @validation
  Scenario: Budget field rejects zero value
    When I enter "0" in the budget input field
    And I tap the "Continue" button
    Then I should see the error message "Please enter a budget greater than 0"
    And I should remain on the "Set Daily Budget" screen

  @negative @validation
  Scenario: Budget field rejects negative value
    When I enter "-50000" in the budget input field
    And I tap the "Continue" button
    Then I should see the error message "Please enter a budget greater than 0"

  @negative @validation
  Scenario: Budget field rejects non-numeric input
    When I enter "abc" in the budget input field
    Then the field should not accept non-numeric characters
    And the "Continue" button should be disabled

  @negative @validation
  Scenario: Budget field rejects empty input
    When I leave the budget input field empty
    And I tap the "Continue" button
    Then I should see the error message "Please enter a budget greater than 0"
    And I should remain on the "Set Daily Budget" screen

  @negative @validation
  Scenario: Budget field rejects special characters
    When I enter "!@#$" in the budget input field
    Then the field should not accept special characters

  # --- Boundary Cases ---

  @positive @boundary
  Scenario: Minimum valid budget amount
    When I enter "1" in the budget input field
    And I tap the "Continue" button
    Then the daily budget should be saved as Rp 1

  @positive @boundary
  Scenario: Large budget amount with IDR formatting
    When I enter "99999999" in the budget input field
    Then the field should display the amount with proper thousands separators
    And the "Continue" button should be enabled

  # --- Locale-Specific ---

  @positive @locale
  Scenario: Budget input handles IDR thousand separator formatting
    When I enter "1500000" in the budget input field
    Then the field should display "Rp 1.500.000"
