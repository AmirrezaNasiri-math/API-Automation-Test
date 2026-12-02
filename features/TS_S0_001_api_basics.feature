# One document scenario = one Feature; every child Scenario is a workbook test case.
@bdd @core
Feature: TS-S0-001 - API and JSON: Check that the Final Update API is available at the correct URL. Check its HTTP methods. Send broken JSON and JSON that is not an object. Check that each bad request gets a clear error.
  Scope: standalone COM simulator only; no real NGPG, bank debit or activation.

  Background:
    Given the normal COM simulator is ready

  # Expectation basis: SIM
  @TC_S0_001_01 @smoke
  Scenario: TC-S0-001-01 - Health check: read the Final Update URL and available modes
    When I read health and the available modes
    Then health and modes match the simulator settings

  # Expectation basis: SIM
  @TC_S0_001_02
  Scenario: TC-S0-001-02 - Wrong URL: reject a POST outside the configured Final Update path
    Given a valid "ba" order
    When I post the order to an unknown FU path
    Then the response is JSON with HTTP 404
    And response field "error" is JSON "not_found"
    And response field "expected" is the configured FU path
    And the response does not report service success

  # Expectation basis: SIM
  @TC_S0_001_03
  Scenario: TC-S0-001-03 - Wrong method: GET on the FU path must not run the service
    When I use GET on the FU path
    Then the response is JSON with HTTP 404
    And response field "error" is JSON "not_found"
    And the response has no "fulfillmentStatus" field
    And the simulator remains healthy

  # Expectation basis: SIM
  @TC_S0_001_04
  Scenario Outline: TC-S0-001-04 - Broken JSON: reject an unfinished body and an extra comma
    When I post broken JSON named "<sample>"
    Then the response is JSON with HTTP 400
    And response field "error" is JSON "bad_request"
    And the response does not report service success
    And the simulator remains healthy

    Examples:
      | sample         |
      | truncated      |
      | trailing-comma |

  # Expectation basis: SIM
  @TC_S0_001_05
  Scenario Outline: TC-S0-001-05 - Wrong JSON root: reject an array, null, text, number or boolean
    When I post <value> as the whole JSON body
    Then the response is JSON with HTTP 400
    And response field "error" is JSON "bad_request"
    And the error message says the JSON body must be an object

    Examples:
      | value  |
      | []     |
      | null   |
      | "text" |
      | 123    |
      | true   |

