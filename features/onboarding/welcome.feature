@mvp @onboarding @P0
Feature: Welcome Screen
  As a new user
  I want to see a clear welcome screen on first launch
  So that I understand what AutoBudget does before granting any permissions

  # Design Reference: "Welcome to AutoBudget" screen
  # PRD: FR-01, FR-02 | MVP: Feature 1

  Background:
    Given the app is freshly installed
    And onboarding has not been completed

  # --- Positive Flows ---

  @positive @smoke
  Scenario: First launch displays Welcome screen
    When I launch the app for the first time
    Then I should see the "Welcome to AutoBudget" screen
    And I should see the heading "AutoBudget"
    And I should see the subtitle "Your spending, tracked automatically."
    And I should see the description "AutoBudget reads your banking notifications to track spending — no manual entry needed. All data stays on your device."
    And I should see the "Get Started" button

  @positive
  Scenario: Tapping Get Started navigates to Notification Access screen
    Given I am on the "Welcome to AutoBudget" screen
    When I tap the "Get Started" button
    Then I should be navigated to the "Notification Access" screen

  # --- Navigation & State ---

  @positive @navigation
  Scenario: Welcome screen is skipped on subsequent launches after onboarding
    Given I have completed the onboarding flow
    When I launch the app
    Then I should be navigated directly to the "Home Dashboard" screen
    And I should not see the "Welcome to AutoBudget" screen

  @positive
  Scenario: Welcome screen is shown again if onboarding was not completed
    Given I launched the app and saw the Welcome screen
    And I closed the app without completing onboarding
    When I relaunch the app
    Then I should see the "Welcome to AutoBudget" screen
