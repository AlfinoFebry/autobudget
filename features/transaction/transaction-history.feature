@mvp @transaction @P1 @history
Feature: Transaction History
  As a user
  I want to view a history of all my transactions
  So that I can review my spending patterns

  # Design Reference: "Transaction History" screen (title: "Transactions")
  # PRD: FR-35, FR-42, FR-43 | MVP: Feature 5

  # --- UI Content Verification ---

  @positive @smoke
  Scenario: Transaction History screen displays correctly
    Given there are transactions for today
    When I navigate to the "Transaction History" screen
    Then I should see the heading "Transactions"
    And I should see the date "Monday, 14 April 2026" (or current date)
    And I should see the daily summary with total spent
    And I should see the number of transactions
    And I should see the percentage of daily budget used

  @positive
  Scenario: Transaction list grouped by time of day
    Given there are transactions at different times today
    When I view the "Transaction History" screen
    Then transactions should be grouped by time of day:
      | Group     |
      | Morning   |
      | Afternoon |
    And each transaction should show the merchant name and amount

  @positive
  Scenario: Transaction History displays daily summary
    Given the daily budget is Rp 200.000
    And the total spent today is Rp 75.000
    And there are 5 transactions today
    When I view the "Transaction History" screen
    Then I should see "Rp 75.000" as the total
    And I should see "5 transactions"
    And I should see "62% of Rp 200.000"

  # --- Transaction Details ---

  @positive
  Scenario: Each transaction row shows required information
    Given a transaction exists for "Starbucks Coffee" with amount Rp 45.000
    When I view the "Transaction History" screen
    Then I should see "Starbucks Coffee" in the list
    And I should see "-Rp 45.000" as the amount

  @positive
  Scenario: Tapping a transaction opens its detail view
    Given a transaction exists in the history
    When I tap on the transaction
    Then I should be navigated to the "Transaction Detail" screen

  # --- Filtering ---

  @positive @filter
  Scenario: View transactions filtered by today
    Given transactions exist for today and yesterday
    When I view the "Transaction History" screen with filter "Today"
    Then only today's transactions should be displayed

  # --- Visual Distinction ---

  @positive
  Scenario: Unverified transactions are visually distinct in history
    Given both verified and unverified transactions exist
    When I view the "Transaction History" screen
    Then unverified transactions should display distinct visual indicators
    And verified transactions should not show the unverified indicator

  # --- Empty State ---

  @positive @empty
  Scenario: Empty state when no transactions exist
    Given no transactions exist for today
    When I view the "Transaction History" screen
    Then I should see the empty state heading "No transactions yet"
    And I should see the message "Your transactions will appear here as they're captured from notifications or added manually."

  # --- Navigation ---

  @positive @navigation
  Scenario: Bottom navigation shows History tab as active
    When I am on the "Transaction History" screen
    Then the "History" tab in the bottom navigation should be active

  @positive @navigation
  Scenario: Navigate to other screens from Transaction History
    Given I am on the "Transaction History" screen
    When I tap the "Home" tab in the bottom navigation
    Then I should be navigated to the "Home Dashboard" screen
