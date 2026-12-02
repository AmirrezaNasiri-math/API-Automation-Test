# One document scenario = one Feature; every child Scenario is a workbook test case.
@bdd @core @smoke
Feature: TS-S0-002 - Bank success: Send a valid bank payment sample in S mode. Check that the same HTTP call returns a successful service result. Check the JSON types and HTTP headers. Check that bank payment details stay the same.
  Scope: standalone COM simulator only; no real NGPG, bank debit or activation.

  Background:
    Given the normal COM simulator is ready

  # Expectation basis: SIM
  @TC_S0_002_01
  Scenario: TC-S0-002-01 - Bank success: return the full BA result in the same HTTP call
    Given a valid "ba" order
    When I send the order in "S" mode
    Then the service result is "S" with code "0"
    And the simulator uses mode "S"
    And response field "abCharged" is JSON false
    And response field "activationDetails" is JSON []

  # Expectation basis: SIM
  @TC_S0_002_02
  Scenario: TC-S0-002-02 - Bank success: keep paymentDetails unchanged and AB payable at zero
    Given a valid "ba" order
    When I send the order in "S" mode
    Then the service result is "S" with code "0"
    And the simulator uses mode "S"
    And the bank payment data stays the same
    And response field "paymentDetails.paidAmount" is JSON 99000
    And response field "paymentDetails.paymentMembers" is JSON []
    And response field "abPayableAmount" is JSON 0
    And response field "abCharged" is JSON false

