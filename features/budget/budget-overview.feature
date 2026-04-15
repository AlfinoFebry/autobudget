@mvp @budget @P0
Feature: Budget Overview
  As a user
  I want to see a detailed view of my daily budget status
  So that I can understand my spending breakdown and budget utilization

  # Design Reference: "Budget Overview" screen (title: "Daily Budget")
  # PRD: FR-40, FR-41, FR-45, BR-02, BR-04, EC-07 | MVP: Feature 5

  # --- UI Content Verification ---

  @positive @smoke
  Scenario: Budget Overview screen displays key metrics
    Given the daily budget limit is Rp 200.000
    And the total spent today is Rp 75.000
    When I navigate to the "Budget Overview" screen
    Then I should see the heading "Daily Budget"
    And I should see the "Daily Limit" with value "Rp 200.000"
    And I should see the "Spent Today" with value "Rp 75.000"

  # --- Budget States ---

  @positive @smoke
  Scenario: Budget within limit displays green state
    Given the daily budget is Rp 200.000
    And the total spent is Rp 75.000
    When I view the "Budget Overview" screen
    Then I should see "Rp 125.000 remaining"
    And I should see the label "Within limit"
    And the state should be displayed in a positive/green style

  @positive @warning
  Scenario: Budget almost at limit displays amber state
    Given the daily budget is Rp 200.000
    And the total spent is Rp 170.000
    When I view the "Budget Overview" screen
    Then I should see "Rp 30.000 remaining"
    And I should see the label "Almost at your limit"
    And the state should be displayed in an amber/yellow warning style

  @positive @warning @smoke
  Scenario: Budget exceeded displays red state
    Given the daily budget is Rp 200.000
    And the total spent is Rp 215.000
    When I view the "Budget Overview" screen
    Then I should see "-Rp 15.000 over budget"
    And I should see the label "Daily goal exceeded"
    And the state should be displayed in a red/error style

  # --- Daily Budget Limit Configuration ---

  @positive
  Scenario: Budget Overview shows budget limit setting option
    When I view the "Budget Overview" screen
    Then I should see the section "Daily Budget Limit"
    And I should see the description "Plan your daily spending ceiling"

  @positive
  Scenario: User changes daily budget mid-day
    Given the daily budget is Rp 200.000
    And the total spent today is Rp 75.000
    When I update the daily budget limit to Rp 300.000
    Then the remaining balance should be recalculated as Rp 225.000
    And a confirmation toast should appear: "Budget updated. Remaining balance recalculated."

  @negative @validation
  Scenario: Budget limit rejects zero value
    When I try to set the daily budget to 0
    Then I should see an error message
    And the budget should not be updated

  @negative @validation
  Scenario: Budget limit rejects negative value
    When I try to set the daily budget to -50000
    Then I should see an error message
    And the budget should not be updated

  # --- Spending Breakdown ---

  @positive
  Scenario: Budget Overview shows spending breakdown by source
    Given the following transactions exist for today:
      | Source  | Transactions | Amount    |
      | GoPay   | 3            | Rp 35.000 |
      | OVO     | 1            | Rp 25.000 |
      | Manual  | 1            | Rp 15.000 |
    When I view the "Budget Overview" screen
    Then I should see the "Spending Breakdown" section
    And I should see "GoPay" with "3 transactions" and "Rp 35.000"
    And I should see "OVO" with "1 transaction" and "Rp 25.000"
    And I should see "Manual" with "1 transaction" and "Rp 15.000"

  # --- Informational Labels ---

  @positive
  Scenario: Budget overview shows midnight reset information
    When I view the "Budget Overview" screen
    Then I should see the text "Budget resets daily at midnight"

  @positive
  Scenario: Budget overview shows non-blocking tip
    When I view the "Budget Overview" screen
    Then I should see the tip "Exceeding your budget won't block transactions"

  # --- Navigation ---

  @positive @navigation
  Scenario: Bottom navigation shows Budget tab as active
    When I am on the "Budget Overview" screen
    Then the "Budget" tab in the bottom navigation should be active

  # --- Empty State ---

  @positive @empty
  Scenario: Budget overview with zero spent shows full budget available
    Given the daily budget is Rp 200.000
    And no transactions exist today
    When I view the "Budget Overview" screen
    Then I should see "Rp 200.000 remaining"
    And I should see the label "Within limit"
    And the spending breakdown should be empty or show "No spending yet"
