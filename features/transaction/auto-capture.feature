@mvp @transaction @P0 @auto-capture
Feature: Auto-Logged Unverified Transactions
  As a user
  I want auto-captured transactions to be clearly marked as unverified
  So that I can review and correct any mistakes before trusting my budget numbers

  # PRD: FR-30, FR-31, FR-32, FR-33, FR-34, BR-01 | MVP: Feature 4
  # Design Reference: "Transaction Detail (Unverified)" screen

  # --- Auto-Capture Flow ---

  @positive @smoke
  Scenario: Successfully parsed notification creates unverified transaction
    Given a notification from "com.gojek.app" is parsed successfully
    And the extracted amount is 45000
    And the extracted merchant is "Starbucks"
    When the transaction is saved
    Then a new transaction record should be created
    And the transaction source should be "auto"
    And the transaction status should be "unverified"
    And the original notification text should be stored

  @positive
  Scenario: Auto-captured transaction stores all required fields
    Given a notification from "com.bca" is parsed with amount 250000 and merchant "Tokopedia"
    When the transaction is saved
    Then the transaction record should contain:
      | Field                   | Value             |
      | amount                  | 250000            |
      | merchant                | Tokopedia         |
      | source                  | auto              |
      | status                  | unverified        |
      | sourcePackageName       | com.bca           |
      | rawNotificationText     | (original text)   |
    And the transactionDate should default to the current date/time

  @positive
  Scenario: Dashboard updates within 3 seconds of auto-capture
    Given the dashboard is open
    When a new auto-captured transaction is saved
    Then the transaction should appear on the dashboard within 3 seconds
    And the total spent and remaining balance should update reactively

  # --- Transaction Detail View ---

  @positive @smoke
  Scenario: Tapping unverified transaction opens detail view
    Given an unverified transaction exists for "Starbucks" with amount Rp 45.000
    When I tap the transaction in the transaction list
    Then I should see the "Transaction Detail" screen
    And I should see the amount "Rp 45.000"
    And I should see "Spent at Starbucks"
    And I should see the field "Merchant" with value "Starbucks"
    And I should see the field "Source" with value "GoPay"
    And I should see the label "Auto-captured"
    And I should see the field "Time" with a valid timestamp
    And I should see the "Original Notification" section
    And I should see the raw notification text in quotes

  @positive
  Scenario: Transaction detail shows original notification text
    Given an unverified transaction exists from "com.gojek.app"
    When I view the transaction detail
    Then I should see the section "Original Notification"
    And I should see the text "GoPay: Payment of Rp 45.000 to Starbucks was successful."
    And I should see the note "This data was verified by our AI engine from notification logs. Manual confirmation ensures budget accuracy."

  # --- Verification Actions ---

  @positive @smoke
  Scenario: Confirm an unverified transaction
    Given an unverified transaction exists
    When I open the transaction detail
    And I tap the "Confirm" button
    Then the transaction status should change to "verified"
    And the remaining balance should be recalculated
    And I should be navigated back to the previous screen

  @positive
  Scenario: Edit and confirm an unverified transaction
    Given an unverified transaction exists with amount Rp 45.000
    When I open the transaction detail
    And I tap the "Edit" button
    And I change the amount to "50000"
    And I change the merchant to "Starbucks Reserve"
    And I save the changes
    Then the transaction amount should be updated to Rp 50.000
    And the merchant should be updated to "Starbucks Reserve"
    And the transaction status should change to "verified"
    And the remaining balance should be recalculated

  @positive
  Scenario: Delete an unverified transaction
    Given an unverified transaction exists with amount Rp 45.000
    And the total spent today is Rp 125.000
    When I open the transaction detail
    And I tap the "Delete" button
    Then a confirmation dialog should appear
    When I confirm the deletion
    Then the transaction should be removed
    And the total spent should be updated to Rp 80.000
    And the remaining balance should increase by Rp 45.000

  # --- Visual Distinction ---

  @positive @smoke
  Scenario: Unverified transactions are visually distinct in list
    Given both verified and unverified transactions exist for today
    When I view the transaction list on the dashboard
    Then unverified transactions should display a distinct visual indicator
    And verified transactions should not display the unverified indicator

  # --- Duplicate Detection (P2) ---

  @positive @P2
  Scenario: Duplicate transaction is flagged with warning badge
    Given a transaction with amount 45000 was captured from a whitelisted app
    When another transaction with amount 45000 is captured within 60 seconds
    Then the second transaction should be saved
    And it should be flagged with a "Possible Duplicate" badge
    And the dashboard should display a duplicate warning for this transaction

  @positive @P2
  Scenario: User dismisses duplicate flag - confirming separate transaction
    Given a transaction is flagged as "Possible Duplicate"
    When I open the transaction detail
    And I dismiss the duplicate warning
    Then the duplicate flag should be removed
    And the transaction should remain as a regular unverified transaction

  @positive @P2
  Scenario: User deletes the duplicate transaction
    Given a transaction is flagged as "Possible Duplicate"
    When I open the transaction detail
    And I tap the "Delete" button
    And I confirm the deletion
    Then the transaction should be removed
    And the remaining balance should be recalculated

  @negative @P2
  Scenario: Duplicate detection does not flag manual entries
    Given a manual transaction with amount 45000 was added
    When another auto-captured transaction with amount 45000 arrives within 60 seconds
    Then the auto-captured transaction should not be flagged as a possible duplicate

  @negative @P2
  Scenario: Transactions outside 60-second window are not flagged
    Given a transaction from "com.gojek.app" with amount 45000 was captured
    And more than 60 seconds have passed
    When another transaction with amount 45000 is captured
    Then the second transaction should not be flagged as a possible duplicate
