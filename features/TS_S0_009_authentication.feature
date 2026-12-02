# One document scenario = one Feature; every child Scenario is a workbook test case.
@bdd @core @auth
Feature: TS-S0-009 - Authentication: Check the local authentication setting. Try correct, missing and wrong Authorization and X-MID values. Check that a request rejected for authentication does not replace the last accepted request.
  Scope: standalone COM simulator only; no real NGPG, bank debit or activation.

  # Expectation basis: SIM
  @TC_S0_009_01
  Scenario: TC-S0-009-01 - Authentication off: accept a valid request without Authorization or X-MID
    Given the normal COM simulator is ready
    And a valid "ba" order
    When I send the order without authentication
    Then the service result is "S" with code "0"

  # Expectation basis: SIM
  @TC_S0_009_02
  Scenario: TC-S0-009-02 - Authentication on: accept the exact configured token and X-MID
    Given the COM simulator with authentication on is ready
    And a valid "ba" order
    When I send the order with valid authentication
    Then the service result is "S" with code "0"

  # Expectation basis: SIM
  @TC_S0_009_03
  Scenario Outline: TC-S0-009-03 - Bad Authorization: reject a missing or wrong token when X-MID is correct
    Given the COM simulator with authentication on is ready
    And a valid "ba" order
    When I send a "<token_state>" token with the correct MID
    Then the response is JSON with HTTP 401
    And response field "error" is JSON "unauthorized"
    And the response does not report service success

    Examples:
      | token_state |
      | missing     |
      | wrong       |

  # Expectation basis: SIM
  @TC_S0_009_04
  Scenario Outline: TC-S0-009-04 - Bad X-MID: reject a missing or wrong MID when Authorization is correct
    Given the COM simulator with authentication on is ready
    And a valid "ba" order
    When I send a "<mid_state>" MID with the correct token
    Then the response is JSON with HTTP 401
    And response field "error" is JSON "unauthorized"
    And the response does not report service success

    Examples:
      | mid_state |
      | missing   |
      | wrong     |

  # Expectation basis: SIM
  @TC_S0_009_05
  Scenario: TC-S0-009-05 - Rejected authentication: keep order A as the last accepted request after order B fails
    Given the COM simulator with authentication on is ready
    And the simulator has accepted order A with correct authentication
    When I send a different order B with a wrong token
    Then the response is JSON with HTTP 401
    And response field "error" is JSON "unauthorized"
    And the last accepted request still contains order A

