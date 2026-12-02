# One document scenario = one Feature; every child Scenario is a workbook test case.
@bdd @extended @timeout
Feature: TS-S0-012 - Timeout: Check TIMEOUT mode. Check that the client stops waiting at its timeout. A separate S request must work while the first request is still waiting. Check the final simulator timeout response. This does not test NGPG code 191.
  Scope: standalone COM simulator only; no real NGPG, bank debit or activation.

  Background:
    Given the COM simulator with a short timeout is ready

  # Expectation basis: SIM
  @TC_S0_012_01
  Scenario: TC-S0-012-01 - Client timeout: stop waiting before the TIMEOUT server response arrives
    Given a valid "ba" order
    When I send TIMEOUT with a client read timeout of 1 second
    Then the client gets a read timeout before the server finishes waiting

  # Expectation basis: SIM
  @TC_S0_012_02
  Scenario: TC-S0-012-02 - Separate request during TIMEOUT: return S while the first call is still waiting
    Given a separate TIMEOUT request is still waiting
    And a valid "ba" order
    And field "msisdn" is set to JSON "9350000002"
    When I send a separate S order while the first request is waiting
    Then the S response matches the second order
    And the S response arrived before the first request finished
    And the first request later returns the simulated timeout

  # Expectation basis: SIM
  @TC_S0_012_03
  Scenario: TC-S0-012-03 - Server timeout: return the final timeout error, then handle a new S request
    Given a valid "ba" order
    When I send TIMEOUT with a client read timeout of 5 seconds
    Then the response is JSON with HTTP 504
    And response field "error" is JSON "simulated_timeout"
    And the timeout response is not the normal F service result
    Given a valid "ba" order
    When I send the order in "S" mode
    Then the service result is "S" with code "0"
    And the order and subscriber fields stay the same

