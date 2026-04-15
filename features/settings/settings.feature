@mvp @settings @P1
Feature: Settings — Budget, App Whitelist, and Diagnostics
  As a user
  I want to manage my daily budget, monitored apps, and notification diagnostics
  So that the app adapts to my financial situation and banking app usage

  # Design Reference: "Settings" screen
  # PRD: FR-60, FR-61, FR-62, FR-63, FR-64 | MVP: Feature 7, Feature 8

  # --- UI Content Verification ---

  @positive @smoke
  Scenario: Settings screen displays all sections
    When I navigate to the "Settings" screen
    Then I should see the heading "Settings"
    And I should see the "Budget" section with text "Budget resets at midnight"
    And I should see the "Notification Capture" section
    And I should see the "Diagnostics" section with text "View captured notifications and parsing results"
    And I should see the "About" section

  # --- Budget Settings ---

  @positive @smoke
  Scenario: View current daily budget limit in Settings
    Given the daily budget is set to Rp 200.000
    When I navigate to the "Settings" screen
    Then I should see the current daily budget limit displayed as "Rp 200.000"

  @positive
  Scenario: Update daily budget limit from Settings
    Given the daily budget is set to Rp 200.000
    When I tap the budget setting
    And I change the budget to "300000"
    And I save the change
    Then the daily budget should update to Rp 300.000
    And the remaining balance for today should be recalculated immediately

  @negative @validation
  Scenario: Budget update rejects zero value
    When I try to update the daily budget to "0"
    Then I should see a validation error
    And the budget should remain unchanged

  @negative @validation
  Scenario: Budget update rejects negative value
    When I try to update the daily budget to "-100000"
    Then I should see a validation error

  @negative @validation
  Scenario: Budget update rejects non-numeric input
    When I try to update the daily budget to "abc"
    Then the input should not be accepted

  # --- Notification Capture ---

  @positive @smoke
  Scenario: Notification capture status shows active
    Given Notification Access permission is granted
    And the listener service is running
    When I view the "Settings" screen
    Then the notification capture status should show "Listening for notifications"

  @negative
  Scenario: Notification capture status shows inactive
    Given Notification Access permission is not granted
    When I view the "Settings" screen
    Then the notification capture status should show as inactive
    And I should see an option to re-grant Notification Access permission

  @positive
  Scenario: Re-grant Notification Access from Settings
    Given the notification capture status shows as inactive
    When I tap the option to re-grant Notification Access
    Then the Android Notification Access settings screen should open

  # --- App Whitelist Management ---

  @positive @smoke
  Scenario: View whitelisted apps in Settings
    Given the following apps are in the whitelist:
      | App Name   | Status |
      | GoPay      | On     |
      | BCA Mobile | On     |
      | OVO        | Off    |
    When I navigate to the whitelist management section
    Then I should see all configured apps with their on/off toggles

  @positive
  Scenario: Toggle an app on in the whitelist
    Given "OVO" is in the whitelist but toggled off
    When I toggle "OVO" on
    Then notifications from "com.ovo.id" should start being processed immediately

  @positive
  Scenario: Toggle an app off in the whitelist
    Given "GoPay" is in the whitelist and toggled on
    When I toggle "GoPay" off
    Then notifications from "com.gojek.app" should stop being processed immediately

  @positive
  Scenario: Add a custom app to the whitelist
    When I tap "Add Custom App"
    And I enter package name "com.example.bank"
    And I enter display name "Example Bank"
    And I save the custom app
    Then "Example Bank" should appear in the whitelist
    And it should be toggled on by default

  @negative @validation
  Scenario: Custom app requires package name
    When I tap "Add Custom App"
    And I leave the package name empty
    And I try to save
    Then I should see a validation error for package name

  @positive
  Scenario: Remove a custom app from the whitelist
    Given "Example Bank" is a custom app in the whitelist
    When I delete "Example Bank"
    Then "Example Bank" should be removed from the whitelist
    And its notifications should no longer be processed

  @negative
  Scenario: Predefined apps cannot be deleted
    Given "GoPay" is a predefined app
    Then the delete option should not be available for "GoPay"
    And I should only be able to toggle it on/off

  # --- Regex Rule Management ---

  @positive
  Scenario: View regex rules for a whitelisted app
    Given "GoPay" has regex rules configured
    When I tap on "GoPay" in the whitelist
    Then I should see the list of associated regex rules
    And each rule should show: pattern, description, and priority

  @positive
  Scenario: Add a custom regex rule for an app
    Given I am viewing regex rules for "GoPay"
    When I tap "Add Rule"
    And I enter the pattern "Rp ([\d.]+)"
    And I enter the description "GoPay payment amount"
    And I set priority to 1
    And I save the rule
    Then the new rule should appear in the rule list
    And it should take effect immediately for subsequent notifications

  @positive
  Scenario: Edit an existing regex rule
    Given a regex rule exists for "GoPay"
    When I tap on the rule to edit
    And I modify the pattern
    And I save the changes
    Then the updated rule should be applied to subsequent notifications

  @positive
  Scenario: Delete a regex rule
    Given a custom regex rule exists for "GoPay"
    When I delete the rule
    Then the rule should be removed
    And it should no longer match incoming notifications

  @negative @validation
  Scenario: Regex rule validation on save - invalid syntax
    Given I am adding a new regex rule
    When I enter an invalid regex pattern "(["
    And I try to save the rule
    Then I should see a validation error indicating invalid regex syntax
    And the rule should not be saved

  @positive
  Scenario: Predefined regex rules can be edited
    Given "GoPay" has predefined regex rules
    When I edit a predefined rule
    And I save the changes
    Then the changes should be applied

  @positive
  Scenario: Restore default regex rules for an app
    Given I have modified predefined regex rules for "GoPay"
    When I tap "Restore Defaults" for "GoPay"
    Then the predefined rules should be restored to their original state

  # --- Diagnostics / Notification Log (Feature 8, P1) ---

  @positive @smoke @diagnostics
  Scenario: Access Notification History from Settings
    When I tap the "Diagnostics" section
    Then I should be navigated to the "Notification History" screen

  @positive @diagnostics
  Scenario: Notification History displays recent notifications
    Given whitelisted app notifications have been received
    When I view the "Notification History" screen
    Then I should see the last 100 notifications from whitelisted apps, newest first
    And each entry should show: app name, timestamp, notification preview (truncated), and parsed/unmatched status

  @positive @diagnostics
  Scenario: Tapping a notification entry expands full text
    Given a notification entry exists in the history
    When I tap on the entry
    Then the full notification text should be displayed

  @positive @diagnostics
  Scenario: Unmatched notifications are highlighted
    Given an unmatched notification exists in the history
    When I view the "Notification History" screen
    Then the unmatched notification should be highlighted with amber/yellow background

  @positive @diagnostics
  Scenario: Successfully parsed notification links to transaction
    Given a notification was successfully parsed and created a transaction
    When I view the notification entry
    Then I should see the linked transaction
    And tapping it should navigate to the transaction detail

  @positive @diagnostics
  Scenario: Unmatched notification count badge in Settings
    Given there are 5 unmatched notifications in the last 7 days
    When I view the "Settings" screen
    Then the "Diagnostics" section should show a badge with count "5"

  @positive @diagnostics @empty
  Scenario: Notification History shows empty state
    Given no whitelisted notifications have been received
    When I view the "Notification History" screen
    Then I should see an empty state message

  # --- About Section ---

  @positive
  Scenario: About section displays app information
    When I view the "Settings" screen
    Then the "About" section should display the app version
    And it should contain relevant app information

  # --- Navigation ---

  @positive @navigation
  Scenario: Bottom navigation shows Settings tab as active
    When I am on the "Settings" screen
    Then the "Settings" tab in the bottom navigation should be active
