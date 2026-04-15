@mvp @dashboard @P0
Feature: Home Dashboard
  As a user
  I want to see my daily budget status at a glance every time I open the app
  So that I immediately know how much I can still spend today

  # Design Reference: "Home Dashboard" screen
  # PRD: FR-40, FR-41, FR-42, FR-43, FR-44, FR-45, BR-02, BR-04, BR-06 | MVP: Feature 5

  # --- UI Content Verification ---

  @positive @smoke
  Scenario: Dashboard displays key budget metrics
    Given the user has set a daily budget of Rp 200.000
    And the total spent today is Rp 125.000
    When I view the "Home Dashboard" screen
    Then I should see the label "Today's Budget"
    And I should see the "Total Spent Today" with value "Rp 125.000"
    And I should see the "Remaining Balance" with value "Rp 75.000"
    And I should see a budget utilization progress indicator

  @positive @smoke
  Scenario: Dashboard displays today's transaction list
    Given there are transactions for today
    When I view the "Home Dashboard" screen
    Then I should see the heading "Today's Transactions"
    And I should see a scrollable list of today's transactions in reverse chronological order
    And each transaction row should show the merchant name
    And each transaction row should show the amount
    And each transaction row should show the time
    And each transaction row should show the verification status icon

  @positive
  Scenario: Dashboard shows transaction details correctly
    Given a transaction exists: "Starbucks" at 09:32 for Rp 45.000 tagged as "Coffee & Drinks"
    When I view the "Home Dashboard" screen
    Then I should see "Starbucks" in the transaction list
    And I should see "09:32 • Coffee & Drinks" as the transaction details
    And I should see "- Rp 45.000" as the transaction amount

  # --- Bottom Navigation ---

  @positive @navigation
  Scenario: Dashboard has correct bottom navigation tabs
    When I view the "Home Dashboard" screen
    Then I should see the bottom navigation bar with tabs:
      | Tab Name      |
      | Home          |
      | Transactions  |
      | Budget        |
      | Settings      |
    And the "Home" tab should be active

  @positive @navigation
  Scenario: Navigate to Transactions tab
    Given I am on the "Home Dashboard" screen
    When I tap the "Transactions" tab in the bottom navigation
    Then I should be navigated to the "Transaction History" screen

  @positive @navigation
  Scenario: Navigate to Budget tab
    Given I am on the "Home Dashboard" screen
    When I tap the "Budget" tab in the bottom navigation
    Then I should be navigated to the "Budget Overview" screen

  @positive @navigation
  Scenario: Navigate to Settings tab
    Given I am on the "Home Dashboard" screen
    When I tap the "Settings" tab in the bottom navigation
    Then I should be navigated to the "Settings" screen

  # --- Budget States ---

  @positive @smoke
  Scenario: Remaining balance displays normally when within budget
    Given the daily budget is Rp 200.000
    And the total spent today is Rp 50.000
    Then the remaining balance should display "Rp 150.000"
    And the remaining balance should be in normal (green/default) color

  @positive @warning
  Scenario: Remaining balance shows amber warning when below 20%
    Given the daily budget is Rp 200.000
    And the total spent today is Rp 170.000
    Then the remaining balance should display "Rp 30.000"
    And the remaining balance should be in amber/yellow warning color

  @positive @warning @smoke
  Scenario: Remaining balance turns red when budget is exceeded
    Given the daily budget is Rp 200.000
    And the total spent today is Rp 215.000
    Then the remaining balance should display "-Rp 15.000"
    And the remaining balance text should be in red color
    And a negative visual emphasis should be visible

  @positive
  Scenario: Exceeding budget does not block transaction logging
    Given the daily budget is Rp 200.000
    And the total spent today is Rp 200.000
    When a new transaction of Rp 50.000 is captured
    Then the transaction should be logged normally
    And the remaining balance should show "-Rp 50.000" in red

  # --- Budget Utilization Indicator ---

  @positive
  Scenario: Budget utilization progress bar reflects spending
    Given the daily budget is Rp 200.000
    And the total spent today is Rp 100.000
    Then the budget utilization indicator should show 50% consumed

  @positive
  Scenario: Budget utilization at 100% or more
    Given the daily budget is Rp 200.000
    And the total spent today is Rp 250.000
    Then the budget utilization indicator should show 100% (capped)

  # --- Reactive Updates ---

  @positive @smoke
  Scenario: Dashboard updates reactively when background transaction is captured
    Given the "Home Dashboard" screen is displayed
    And the total spent is Rp 75.000
    When a new auto-captured transaction of Rp 20.000 is saved in the background
    Then the total spent should update to Rp 95.000
    And the remaining balance should decrease by Rp 20.000
    And the new transaction should appear in the "Today's Transactions" list
    And no pull-to-refresh should be required

  @positive
  Scenario: Dashboard updates immediately after manual transaction
    Given the "Home Dashboard" screen is displayed
    When I add a manual transaction of Rp 30.000
    And I return to the dashboard
    Then the total spent should reflect the new transaction
    And the transaction should appear in the list

  @positive
  Scenario: Deleting a transaction updates the dashboard balance
    Given the total spent today is Rp 125.000
    And I delete a transaction of Rp 45.000
    Then the total spent should update to Rp 80.000
    And the remaining balance should increase by Rp 45.000

  # --- Budget Reset ---

  @positive @business-rule
  Scenario: Daily budget resets at midnight
    Given the daily budget is Rp 200.000
    And today's total spent is Rp 150.000
    When midnight (local time) passes
    Then the total spent today should reset to Rp 0
    And the remaining balance should reset to Rp 200.000
    And the transaction list should show no transactions for the new day

  # --- Empty State ---

  @positive @empty
  Scenario: Dashboard shows empty state when no transactions exist
    Given no transactions have been captured or entered today
    When I view the "Home Dashboard" screen
    Then the total spent should show "Rp 0"
    And the remaining balance should equal the daily budget limit
    And the transaction list should show an empty state message

  # --- FAB ---

  @positive
  Scenario: Floating action button is visible on dashboard
    When I view the "Home Dashboard" screen
    Then I should see a floating action button "+"
    And tapping it should navigate to the "Add Transaction" screen

  # --- Duplicate Warning on Dashboard ---

  @positive @P2
  Scenario: Dashboard shows duplicate warning on flagged transaction
    Given a transaction flagged as "Possible Duplicate" exists
    When I view the "Home Dashboard" screen
    Then I should see a duplicate warning label on that transaction
    And the label should read "Possible Duplicate: Similar amount found yesterday."

  # --- Performance ---

  @positive @performance
  Scenario: Dashboard loads within performance threshold
    When I launch the app (warm start)
    Then the "Home Dashboard" should load in less than 500 milliseconds

  @positive @performance
  Scenario: Transaction list renders smoothly
    Given there are 100 transactions for today
    When I scroll through the transaction list
    Then the list should render at 60 frames per second without jank
