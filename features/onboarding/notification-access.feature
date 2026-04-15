@mvp @onboarding @P0 @permission
Feature: Notification Access Permission
  As a new user
  I want a clear explanation of why AutoBudget needs Notification Access
  So that I feel confident granting the permission and understand the privacy implications

  # Design Reference: "Notification Access" screen (title: "Enable Notification Access")
  # PRD: FR-01, FR-02, FR-03, FR-04 | MVP: Feature 1

  Background:
    Given I am on the "Notification Access" screen

  # --- UI Content Verification ---

  @positive @smoke
  Scenario: Notification Access screen displays privacy explanation
    Then I should see the heading "Enable Notification Access"
    And I should see the text "AutoBudget needs permission to read notifications from your banking apps. We only read transaction amounts and merchants — nothing else. No data ever leaves your device."
    And I should see the text "Without notification access, you'll need to add transactions manually."
    And I should see the label "Privacy First Finance"
    And I should see the "Grant Access" button
    And I should see the "Skip for Now" button

  # --- Positive Flows ---

  @positive @smoke
  Scenario: Tapping Grant Access opens Android system settings
    When I tap the "Grant Access" button
    Then the Android Notification Access settings screen should open
    And I should see AutoBudget in the list of apps

  @positive
  Scenario: Permission granted - proceed to Set Daily Budget
    Given I tapped "Grant Access" and navigated to Android settings
    When I enable Notification Access for AutoBudget
    And I return to the app
    Then the app should detect that permission is granted
    And I should be navigated to the "Set Daily Budget" screen

  @positive
  Scenario: Permission status is rechecked on return to app
    Given I tapped "Grant Access" and navigated to Android settings
    When I return to the app without changing any settings
    Then the app should recheck the permission status automatically
    And I should remain on the "Notification Access" screen
    And I should still see the "Grant Access" button

  # --- Negative Flows ---

  @negative
  Scenario: User skips permission - limited mode warning
    When I tap the "Skip for Now" button
    Then I should see a warning message indicating only manual entry will be available
    And I should see an option to retry granting permission
    And I should see an option to continue without permission

  @negative
  Scenario: User skips permission and continues - manual-only mode
    Given I tapped "Skip for Now"
    And I see the limited mode warning
    When I choose to continue without permission
    Then I should be navigated to the "Set Daily Budget" screen
    And the app should operate in manual-entry-only mode

  @negative
  Scenario: User retries permission after initial skip
    Given I tapped "Skip for Now"
    And I see the limited mode warning
    When I choose to retry granting permission
    Then the Android Notification Access settings screen should open

  # --- Edge Cases ---

  @negative @edge
  Scenario: User grants and then revokes permission before returning
    Given I tapped "Grant Access" and navigated to Android settings
    And I enabled Notification Access for AutoBudget
    And I then disabled Notification Access for AutoBudget
    When I return to the app
    Then the app should detect that permission is not granted
    And I should remain on the "Notification Access" screen

  @positive @edge
  Scenario: Deep link fallback if system settings page varies by OEM
    Given I am using a device with a non-standard settings UI
    When I tap the "Grant Access" button
    Then the app should attempt to open the Notification Access settings
    And if the deep link fails, generic instructions should be displayed
