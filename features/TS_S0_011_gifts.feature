# One document scenario = one Feature; every child Scenario is a workbook test case.
@bdd @extended
Feature: TS-S0-011 - Gift items: Check the available Gift results: success, failure and partial success. Check each item, recipient and status. Check optional parent offerCode. Bad gift items, required null values and negative gift amounts must get a clear error.
  Scope: standalone COM simulator only; no real NGPG, bank debit or activation.

  Background:
    Given the normal COM simulator is ready

  # Expectation basis: SIM
  @TC_S0_011_01
  Scenario Outline: TC-S0-011-01 - Gift results: create the correct success or failure status for each generated item
    Given a valid "gift" order
    When I send the order in "<mode>" mode
    Then the created gift items have status "<mode>" and code "<code>"

    Examples:
      | mode | code |
      | S    | 0    |
      | F    | 5004 |

  # Expectation basis: SIM
  @TC_S0_011_02
  Scenario: TC-S0-011-02 - Gift item data: keep each recipient, offer and amount when adding result fields
    Given a valid "gift" order
    And the request includes two gift items
    When I send the order in "S" mode
    Then the service result is "S" with code "0"
    And both gift items keep their input details
    And gift item results are "S" and "S"

  # Expectation basis: SIM
  @TC_S0_011_03
  Scenario: TC-S0-011-03 - Partial Gift: return parent I, one successful item and one failed item
    Given a valid "gift" order
    And the request includes two gift items
    When I send the order in "I" mode
    Then the service result is "I" with code "5002"
    And gift item results are "S" and "F"
    And each gift item has a nonempty fulfillmentReferenceId

  # Expectation basis: SIM
  @TC_S0_011_04
  Scenario Outline: TC-S0-011-04 - Optional Gift offerCode: allow a missing or null parent value and keep item offers
    Given a valid "gift" order
    And the request includes two gift items
    And the optional parent offerCode is <state>
    When I send the order in "<mode>" mode
    Then the parent offerCode is missing and item offers stay filled in mode "<mode>"

    Examples:
      | state   | mode |
      | omitted | S    |
      | omitted | F    |
      | omitted | I    |
      | null    | S    |
      | null    | F    |
      | null    | I    |

  # Expectation basis: QA
  @TC_S0_011_05 @validation
  Scenario: TC-S0-011-05 - Negative Gift amount: reject -1 in an item instead of reporting successful activation
    Given a valid "gift" order
    And the request includes two gift items
    And field "activationDetails[0].amount" is set to JSON -1
    When I send the order in "S" mode
    Then the request gets a clear validation error

  # Expectation basis: QA
  @TC_S0_011_06 @validation
  Scenario Outline: TC-S0-011-06 - Bad Gift item: reject invalid or required-null values without dropping the item
    Given a valid "gift" order
    And the request includes two gift items
    And field "<field>" is set to JSON <value>
    When I send the order in "S" mode
    Then the request gets a clear validation error

    Examples:
      | field                              | value |
      | activationDetails[0]               | null  |
      | activationDetails[0]               | 1     |
      | activationDetails[0]               | {}    |
      | activationDetails[0].serviceMsisdn | null  |
      | activationDetails[0].amount        | null  |

