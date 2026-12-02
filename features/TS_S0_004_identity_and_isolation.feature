# One document scenario = one Feature; every child Scenario is a workbook test case.
@bdd @core
Feature: TS-S0-004 - IDs and separate orders: Check that each response keeps the correct subscriber, service, order IDs and payment data. Send separate orders and check that their data does not mix. Check that last-request shows the latest request body and its original channel.
  Scope: standalone COM simulator only; no real NGPG, bank debit or activation.

  Background:
    Given the normal COM simulator is ready

  # Expectation basis: SIM
  @TC_S0_004_01
  Scenario Outline: TC-S0-004-01 - Same IDs: return the input subscriber, service and order IDs in S and F
    Given a valid "ba" order
    And field "msisdn" is set to JSON "9350000001"
    And field "ipsReferenceId" is set to JSON "0000123456"
    When I send the order in "<mode>" mode
    Then the service result is "<mode>" with code "<code>"
    And the simulator uses mode "<mode>"
    And the order and subscriber fields stay the same

    Examples:
      | mode | code |
      | S    | 0    |
      | F    | 5001 |

  # Expectation basis: SIM
  @TC_S0_004_02
  Scenario Outline: TC-S0-004-02 - Separate orders: do not mix IDs, amounts or results between calls
    Given two separate bank orders with different IDs and amounts
    When I send the two orders in "<first>" then "<second>" modes
    Then each response matches its own order and mode

    Examples:
      | first | second |
      | S     | S      |
      | S     | F      |
      | F     | S      |

  # Expectation basis: SIM
  @TC_S0_004_03
  Scenario: TC-S0-004-03 - Latest request: record the exact body, original channel, headers and URL
    Given two separate bank orders with different IDs and amounts
    When I send each order in S mode and read the saved latest request
    Then each saved request has the correct latest body, channel, headers and path

