# One document scenario = one Feature; every child Scenario is a workbook test case.
@bdd @core @smoke
Feature: TS-S0-003 - Bank failure: Send a bank payment sample in F mode. Check the failure code and message in the same HTTP call, even when the input payment is successful. HTTP 200 means the call worked. It does not mean the service was completed.
  Scope: standalone COM simulator only; no real NGPG, bank debit or activation.

  Background:
    Given the normal COM simulator is ready

  # Expectation basis: SIM
  @TC_S0_003_01
  Scenario: TC-S0-003-01 - Bank failure: return fulfillment F even when HTTP is 200
    Given a valid "ba" order
    When I send the order in "F" mode
    Then the service result is "F" with code "5001"
    And the simulator uses mode "F"
    And response field "abCharged" is JSON false
    And response field "activationDetails" is JSON []

  # Expectation basis: SIM
  @TC_S0_003_02
  Scenario: TC-S0-003-02 - Bank failure after payment success: keep the original bank payment data
    Given a valid "ba" order
    And the input payment status is successful
    When I send the order in "F" mode
    Then the service result is "F" with code "5001"
    And the simulator uses mode "F"
    And the bank payment data stays the same
    And response field "paymentDetails.paidAmount" is JSON 99000

