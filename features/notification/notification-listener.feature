@mvp @notification @P0 @background
Feature: Background Notification Listener Service
  As a user
  I want the app to automatically detect my banking notifications in the background
  So that my spending is tracked without any effort on my part

  # PRD: FR-10, FR-11, FR-12, FR-13, FR-14, FR-15 | MVP: Feature 2
  # No dedicated design screen — background service behavior

  # --- Service Lifecycle ---

  @positive @smoke
  Scenario: Service starts automatically after permission is granted
    Given Notification Access permission is granted
    When I complete the onboarding flow
    Then the notification listener service should start automatically
    And the service should run as a foreground service
    And a persistent low-priority notification should appear saying "AutoBudget is tracking your spending"

  @positive
  Scenario: Service status is visible in Settings
    Given the notification listener service is running
    When I navigate to the "Settings" screen
    Then I should see the "Notification Capture" section
    And I should see the status "Listening for notifications"

  @positive
  Scenario: Service restarts after device reboot
    Given the notification listener service was running
    And the device is rebooted
    When the device finishes booting
    Then the notification listener service should restart automatically
    And the persistent notification should reappear

  @positive
  Scenario: Service restarts after being killed by OS
    Given the notification listener service is running
    When the OS kills the service due to resource constraints
    Then the service should attempt to restart automatically
    And the service should re-register on next app open

  # --- Notification Filtering ---

  @positive @smoke
  Scenario: Whitelisted app notification is processed
    Given "GoPay" (com.gojek.app) is in the whitelist
    And the notification listener service is running
    When a notification from "com.gojek.app" is received
    Then the notification text, title, package name, and timestamp should be forwarded for processing

  @negative @smoke
  Scenario: Non-whitelisted app notification is silently ignored
    Given "Instagram" (com.instagram.android) is not in the whitelist
    And the notification listener service is running
    When a notification from "com.instagram.android" is received
    Then the notification should be silently discarded
    And no data should be stored or logged for this notification

  @positive
  Scenario: Multiple whitelisted apps are monitored simultaneously
    Given the following apps are in the whitelist:
      | Package Name    |
      | com.gojek.app   |
      | com.bca         |
      | id.dana         |
    When notifications arrive from all three apps
    Then all three notifications should be processed

  @negative
  Scenario: Toggling off a whitelisted app stops processing its notifications
    Given "OVO" (com.ovo.id) is in the whitelist and toggled on
    When I toggle off "OVO" in Settings
    And a notification from "com.ovo.id" is received
    Then the notification should be silently ignored

  # --- Service Unavailability ---

  @negative @edge
  Scenario: Service inactive when permission is not granted
    Given Notification Access permission is not granted
    When I navigate to the "Settings" screen
    Then the notification capture status should show as inactive
    And I should see an option to re-grant permission

  @negative @edge
  Scenario: Service does not start in manual-only mode
    Given the user skipped Notification Access during onboarding
    Then the notification listener service should not be running
    And no foreground notification should be displayed

  # --- Battery & Performance ---

  @positive @performance
  Scenario: Service does not exceed battery drain threshold
    Given the notification listener service is running
    And it processes up to 50 notifications per day
    Then the additional daily battery drain should not exceed 2%

  @positive
  Scenario: Foreground notification is minimal and non-intrusive
    Given the notification listener service is running
    Then the foreground notification should be low-priority
    And it should display "AutoBudget is tracking your spending"
    And it should not produce sound or vibration
