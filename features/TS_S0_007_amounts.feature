# One document scenario = one Feature; every child Scenario is a workbook test case.
@bdd @core
Feature: TS-S0-007 - Amounts: Check that amounts cannot be negative. Check that unused payment parts can be zero, but an ordinary BA total must be above zero. Check matching bank amounts. Check small, decimal and very large amounts without hidden changes.
  Scope: standalone COM simulator only; no real NGPG, bank debit or activation.

  Background:
    Given the normal COM simulator is ready

  # Expectation basis: QA
  @TC_S0_007_01 @validation
  Scenario Outline: TC-S0-007-01 - Negative amount: reject -1 in each amountDetails field separately
    Given a valid "ba" order
    And field "amountDetails.<field>" is set to JSON -1
    When I send the order in "S" mode
    Then the request gets a clear validation error

    Examples:
      | field                 |
      | totalAmount           |
      | discountAmount        |
      | taxAmount             |
      | totalPaidAmount       |
      | bankPaidAmount        |
      | walletPaidAmount      |
      | loanPaidAmount        |
      | mainAccountPaidAmount |
      | loyaltyPointsAmount   |
      | revertedAmount        |

  # Expectation basis: QA
  @TC_S0_007_02 @validation
  Scenario Outline: TC-S0-007-02 - Negative paid amount: reject -1 in the parent BA payment and an AB member
    Given a valid "<sample>" order
    And field "<field>" is set to JSON -1
    When I send the order in "<mode>" mode
    Then the request gets a clear validation error

    Examples:
      | sample | field                                       | mode |
      | ba     | paymentDetails.paidAmount                   | S    |
      | ab     | paymentDetails.paymentMembers[0].paidAmount | AB_S |

  # Expectation basis: QA
  @TC_S0_007_03 @validation
  Scenario: TC-S0-007-03 - Negative AB payable: reject abPayableAmount=-1 without reporting a charge
    Given a valid "ab" order
    And field "abPayableAmount" is set to JSON -1
    When I send the order in "AB_S" mode
    Then the request gets a clear validation error

  # Expectation basis: SIM
  @TC_S0_007_04
  Scenario: TC-S0-007-04 - Valid zero parts: accept unused zero amounts in a bank order with a positive total
    Given a valid "ba" order
    And unused bank payment parts are zero and the total is above zero
    When I send the order in "S" mode
    Then the service result is "S" with code "0"
    And the bank payment data stays the same
    And response field "activationDetails" is JSON []

  # Expectation basis: SIM
  @TC_S0_007_05
  Scenario: TC-S0-007-05 - Small amount: keep a valid whole-unit paid amount of 1 unchanged
    Given a valid "ba" order
    And the bank amounts match a total of 1
    When I send the order in "S" mode
    Then the service result is "S" with code "0"
    And response field "paymentDetails.paidAmount" is JSON 1

  # Expectation basis: QA
  @TC_S0_007_06 @validation
  Scenario: TC-S0-007-06 - Wrong bank total: reject paid totals that do not equal base amount plus tax when discount is zero
    Given a valid "ba" order
    And field "amountDetails.totalPaidAmount" is set to JSON 99001
    And field "amountDetails.bankPaidAmount" is set to JSON 99001
    And field "paymentDetails.paidAmount" is set to JSON 99001
    When I send the order in "S" mode
    Then the request gets a clear validation error

  # Expectation basis: QA
  @TC_S0_007_07 @validation
  Scenario: TC-S0-007-07 - Wrong bank part: reject bankPaidAmount that does not match totalPaidAmount
    Given a valid "ba" order
    And field "amountDetails.bankPaidAmount" is set to JSON 98999
    And field "paymentDetails.paidAmount" is set to JSON 98999
    When I send the order in "S" mode
    Then the request gets a clear validation error

  # Expectation basis: QA
  @TC_S0_007_08 @validation
  Scenario: TC-S0-007-08 - Wrong payment detail: reject BA paidAmount that does not match bankPaidAmount
    Given a valid "ba" order
    And field "paymentDetails.paidAmount" is set to JSON 98999
    When I send the order in "S" mode
    Then the request gets a clear validation error

  # Expectation basis: QA
  @TC_S0_007_09
  Scenario: TC-S0-007-09 - Very large amount: keep the exact integer or return a clear limit error
    Given a valid "ba" order
    And the bank amounts match a total of 1000000000000000000000000000000
    When I send the order in "S" mode
    Then the amount 1000000000000000000000000000000 stays exact or gets a clear limit error
    And an accepted large integer is saved without losing digits

  # Expectation basis: QA
  @TC_S0_007_10
  Scenario: TC-S0-007-10 - Decimal amount: keep 1.25 exactly or return a clear precision error
    Given a valid "ba" order
    And the bank amounts match a total of 1.25
    When I send the order in "S" mode
    Then the amount 1.25 stays exact or gets a clear limit error

  # Expectation basis: QA
  @TC_S0_007_11 @validation
  Scenario Outline: TC-S0-007-11 - Zero BA total: reject an all-zero bank request in ordinary S and F modes
    Given a valid "ba" order
    And every amount is zero
    When I send the order in "<mode>" mode
    Then the request gets a clear validation error

    Examples:
      | mode |
      | S    |
      | F    |

