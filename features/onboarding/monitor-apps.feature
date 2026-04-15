@mvp @onboarding @P0 @whitelist
Feature: Monitor Apps Selection (Onboarding)
  As a new user
  I want to select which banking and e-wallet apps to monitor
  So that AutoBudget only reads notifications from apps I choose

  # Design Reference: "Monitor Apps" screen (title: "Choose Apps to Monitor")
  # PRD: FR-06, FR-11 | MVP: Feature 1

  Background:
    Given I am on the "Monitor Apps" screen during onboarding

  # --- UI Content Verification ---

  @positive @smoke
  Scenario: Monitor Apps screen displays predefined apps with toggles
    Then I should see the heading "Choose Apps to Monitor"
    And I should see the description "AutoBudget will securely scan notifications from these apps to categorize your spending automatically."
    And I should see the following predefined apps with toggles:
      | App Name        | Package Name           |
      | GoPay           | com.gojek.app          |
      | OVO             | com.ovo.id             |
      | Dana            | id.dana                |
      | BCA Mobile      | com.bca                |
      | Mandiri Online  | com.bankmandiri.livin  |
      | ShopeePay       | com.shopee.id          |
    And I should see the "Privacy Guaranteed" section
    And I should see the text "We only read notification text to identify transactions. We never access your account balances directly or store your personal banking credentials."
    And I should see the "Continue" button

  # --- Positive Flows ---

  @positive @smoke
  Scenario: Select specific apps to monitor
    When I toggle on "GoPay"
    And I toggle on "BCA Mobile"
    And I tap the "Continue" button
    Then "GoPay" and "BCA Mobile" should be saved to the whitelist
    And I should be navigated to the "Home Dashboard" screen

  @positive
  Scenario: Select all apps to monitor
    When I toggle on all predefined apps
    And I tap the "Continue" button
    Then all predefined apps should be saved to the whitelist
    And I should be navigated to the "Home Dashboard" screen

  @positive
  Scenario: Continue with no apps selected
    Given no apps are toggled on
    When I tap the "Continue" button
    Then the whitelist should be empty
    And I should be navigated to the "Home Dashboard" screen
    And only manual transaction entry should be functional

  @positive
  Scenario: Toggle app on and off before continuing
    When I toggle on "OVO"
    And I toggle off "OVO"
    And I tap the "Continue" button
    Then "OVO" should not be in the whitelist

  # --- State Verification ---

  @positive
  Scenario: Predefined apps have correct default toggle state
    Then all predefined app toggles should be off by default

  @positive
  Scenario: Completing Monitor Apps finalizes onboarding
    When I select at least one app
    And I tap the "Continue" button
    Then onboarding should be marked as completed
    And I should be navigated to the "Home Dashboard" screen
    And subsequent app launches should go directly to the "Home Dashboard"

  # --- Edge Cases ---

  @positive @edge
  Scenario: App not installed on device still appears in list
    Given "Dana" is not installed on the device
    Then "Dana" should still appear in the predefined apps list
    And the toggle should be functional
    # Assumption: Uninstalled apps are shown but notifications won't be received
