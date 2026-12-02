# One document scenario = one Feature; every child Scenario is a workbook test case.
@bdd @core
Feature: TS-S0-008 - Mode choice: Check how the simulator chooses its mode: header first, then query, then default. Check supported short names, upper/lower case and spaces. A bad mode must get a clear error. A bad default update must not change the last valid default.
  Scope: standalone COM simulator only; no real NGPG, bank debit or activation.

  Background:
    Given the normal COM simulator is ready

  # Expectation basis: SIM
  @TC_S0_008_01
  Scenario Outline: TC-S0-008-01 - Default mode: set S and F, read them back and use them without a request override
    Given the default simulator mode is "<mode>"
    And a valid "ba" order
    When I read the default mode and send the order without a mode header or query
    Then the saved default and service result both use "<mode>"

    Examples:
      | mode |
      | S    |
      | F    |

  # Expectation basis: SIM
  @TC_S0_008_02
  Scenario: TC-S0-008-02 - Mode order: use the nonempty header before the query and default
    Given the default simulator mode is "S"
    And a valid "ba" order
    When I send a mode header "F" with query mode "S"
    Then the service result is "F" with code "5001"
    And the simulator uses mode "F"

  # Expectation basis: SIM
  @TC_S0_008_03
  Scenario Outline: TC-S0-008-03 - Query mode: use it before the default when the header is missing or empty
    Given the default simulator mode is "S"
    And a valid "ba" order
    When I send query mode "F" with a "<header_state>" mode header
    Then the service result is "F" with code "5001"
    And the simulator uses mode "F"

    Examples:
      | header_state |
      | absent       |
      | empty        |

  # Expectation basis: SIM
  @TC_S0_008_04
  Scenario Outline: TC-S0-008-04 - Mode names: accept supported lower case, spaces and BA names as S or F
    Given a valid "ba" order
    When I send mode JSON <value> through the <transport>
    Then the service result is "<expected>" with code "<code>"
    And the simulator uses mode "<expected>"

    Examples:
      | value  | transport | expected | code |
      | "s"    | header    | S        | 0    |
      | "f"    | header    | F        | 5001 |
      | " s "  | query     | S        | 0    |
      | " f "  | query     | F        | 5001 |
      | "BA_S" | header    | S        | 0    |
      | "BA_F" | header    | F        | 5001 |

  # Expectation basis: SIM
  @TC_S0_008_05
  Scenario Outline: TC-S0-008-05 - Unknown mode: return a clear error instead of a successful service result
    Given a valid "ba" order
    When I send mode JSON "UNKNOWN" through the <transport>
    Then the response is JSON with HTTP 400
    And response field "error" is JSON "bad_request"
    And the error message contains "unknown mode"
    And the simulator remains healthy

    Examples:
      | transport |
      | header    |
      | query     |

  # Expectation basis: SIM
  @TC_S0_008_06
  Scenario: TC-S0-008-06 - Bad default update: reject UNKNOWN and keep the previous valid default
    Given the default simulator mode is "F"
    And a valid "ba" order
    When I update the default mode to "UNKNOWN"
    Then the response is JSON with HTTP 400
    And response field "error" is JSON "bad_request"
    And the default simulator mode stays "F"
    When I send the order without a mode header or query
    Then the service result is "F" with code "5001"
    And the simulator uses mode "F"

