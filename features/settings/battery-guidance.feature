@mvp @P2 @battery
Feature: Battery Optimization Guidance
  As a user on a Xiaomi, Samsung, or Huawei phone
  I want the app to guide me through manufacturer-specific settings
  So that the background service captures notifications reliably

  # PRD: EC-03, R-03 | MVP: Feature 10

  # --- Device Detection ---

  @positive @smoke
  Scenario: App detects device manufacturer and shows relevant guidance
    Given I am on a device with manufacturer "<manufacturer>"
    When battery optimization guidance is displayed
    Then I should see manufacturer-specific instructions for "<manufacturer>"

    Examples:
      | manufacturer |
      | Samsung      |
      | Xiaomi       |
      | Huawei       |
      | Oppo         |

  @positive
  Scenario: Deep link to battery optimization settings
    Given the app detects the device manufacturer
    When the guidance offers a direct link to battery settings
    Then tapping the link should open the device's battery optimization settings page

  @positive
  Scenario: Learn more link points to dontkillmyapp.com
    When I view the battery optimization guidance
    Then I should see a "Learn more" link
    And tapping it should navigate to "dontkillmyapp.com"

  # --- Accessibility from Settings ---

  @positive
  Scenario: Battery guidance is accessible from Settings
    When I navigate to the "Settings" screen
    Then I should see an option to access battery optimization guidance
    And tapping it should display the manufacturer-specific instructions

  # --- Generic Fallback ---

  @positive @edge
  Scenario: Generic instructions for unsupported manufacturers
    Given I am on a device with an unrecognized manufacturer
    When battery optimization guidance is displayed
    Then I should see generic instructions: "Look for battery optimization settings"
    And I should see the "Learn more" link to dontkillmyapp.com
