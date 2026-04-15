@mvp @regex @P0 @parsing
Feature: Regex Parsing Engine
  As the system
  I want to extract transaction data from notification text using configurable regex patterns
  So that transactions are automatically logged without user input

  # PRD: FR-20 to FR-26 | MVP: Feature 3

  # --- Successful Parsing ---

  @positive @smoke
  Scenario: Parse transaction amount from GoPay notification
    Given a regex rule exists for "com.gojek.app"
    When the engine receives notification text "GoPay: Payment of Rp 45.000 to Starbucks was successful."
    And the source package is "com.gojek.app"
    Then the parsed amount should be 45000
    And the parsed merchant should be "Starbucks"

  @positive @smoke
  Scenario: Parse transaction amount from BCA notification
    Given a regex rule exists for "com.bca"
    When the engine receives notification text "BCA: Transaksi Debit Rp1.500.000 di Tokopedia berhasil."
    And the source package is "com.bca"
    Then the parsed amount should be 1500000
    And the parsed merchant should be "Tokopedia"

  @positive
  Scenario: Parse transaction amount from OVO notification
    Given a regex rule exists for "com.ovo.id"
    When the engine receives notification text "OVO Payment Rp 25.000 at Indomaret completed."
    And the source package is "com.ovo.id"
    Then the parsed amount should be 25000
    And the parsed merchant should be "Indomaret"

  @positive
  Scenario: Parse transaction amount from Dana notification
    Given a regex rule exists for "id.dana"
    When the engine receives notification text "Dana: Transfer Rp 100.000 ke John Doe berhasil."
    And the source package is "id.dana"
    Then the parsed amount should be 100000

  @positive
  Scenario: Parse transaction amount from Mandiri notification
    Given a regex rule exists for "com.bankmandiri.livin"
    When the engine receives notification text "Mandiri: Debit Rp 250.000 pada 14/04/2026 berhasil"
    And the source package is "com.bankmandiri.livin"
    Then the parsed amount should be 250000

  # --- Locale-Specific Number Formats ---

  @positive @locale
  Scenario Outline: Handle Indonesian locale number formats
    Given a regex rule exists for the source package
    When the engine receives notification text containing "<amount_text>"
    Then the parsed amount should be <expected_amount>

    Examples:
      | amount_text      | expected_amount |
      | Rp1.500.000      | 1500000         |
      | Rp 25.000        | 25000           |
      | IDR 100,000      | 100000          |
      | Rp 50.000        | 50000           |
      | IDR100000        | 100000          |
      | Rp1.500.000,00   | 1500000         |

  # --- First Match Wins ---

  @positive
  Scenario: First matching regex rule is used when multiple rules exist
    Given the following regex rules exist for "com.gojek.app" ordered by priority:
      | Priority | Pattern                  |
      | 1        | Payment of Rp ([\d.]+)   |
      | 2        | Rp ([\d.]+)              |
    When the engine receives notification text "GoPay: Payment of Rp 45.000 to Starbucks was successful."
    Then the rule with priority 1 should be applied
    And only one transaction should be created

  # --- Unmatched Notifications ---

  @negative @smoke
  Scenario: Unmatched notification is logged for review
    Given regex rules exist for "com.gojek.app"
    When the engine receives notification text "GoPay: Your voucher expires tomorrow!"
    And the source package is "com.gojek.app"
    And no regex pattern matches the text
    Then the notification should be logged in the notification log
    And the log entry should have parsed status as false
    And no transaction should be created

  # --- Promotional / False Positive Filtering ---

  @negative
  Scenario: Promotional notification containing amount is excluded
    Given regex rules for "com.gojek.app" include negative patterns for "promo", "cashback", "voucher"
    When the engine receives notification text "GoPay: Promo! Get cashback Rp 10.000 on your next purchase!"
    Then no transaction should be created
    And the notification should be logged as unmatched

  @negative
  Scenario: Marketing notification with discount amount is excluded
    Given regex rules for "com.ovo.id" include negative patterns for "diskon"
    When the engine receives notification text "OVO: Diskon Rp 5.000 untuk pembelian berikutnya!"
    Then no transaction should be created

  # --- Predefined Profiles ---

  @positive @smoke
  Scenario: App ships with at least 5 predefined regex profiles
    When I check the predefined regex profiles
    Then the following profiles should exist:
      | App Name        | Package Name           |
      | GoPay           | com.gojek.app          |
      | OVO             | com.ovo.id             |
      | Dana            | id.dana                |
      | BCA Mobile      | com.bca                |
      | Mandiri Online  | com.bankmandiri.livin  |

  # --- Performance ---

  @positive @performance
  Scenario: Parsing completes within performance threshold
    Given a regex rule exists for "com.gojek.app"
    When the engine processes a notification
    Then parsing should complete in less than 50 milliseconds

  # --- Edge Cases ---

  @negative @edge
  Scenario: Notification with no amount text
    Given a regex rule exists for "com.gojek.app"
    When the engine receives notification text "GoPay: Login successful from new device."
    Then no amount should be extracted
    And no transaction should be created
    And the notification should be logged as unmatched

  @negative @edge
  Scenario: Notification with multiple amounts
    Given a regex rule exists for "com.gojek.app"
    When the engine receives notification text "GoPay: Payment of Rp 45.000. Balance: Rp 200.000"
    Then the parsed amount should be 45000
    And the balance amount should not be used as the transaction amount
