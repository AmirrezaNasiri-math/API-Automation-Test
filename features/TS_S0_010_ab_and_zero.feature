# One document scenario = one Feature; every child Scenario is a workbook test case.
@bdd @extended
Feature: TS-S0-010 - AB and free orders: Check the AB and zero-payment samples available in the simulator. Ordinary AB needs abPayableAmount above zero. ZERO_S accepts input amounts but returns zero payable and paid amounts with no charge. Check AB amounts, abCharged and non-AB payment members. These results do not prove a real charge or reversal.
  Scope: standalone COM simulator only; no real NGPG, bank debit or activation.

  Background:
    Given the normal COM simulator is ready

  # Expectation basis: SIM
  @TC_S0_010_01
  Scenario: TC-S0-010-01 - AB success: report the payable amount as paid and set abCharged=true
    Given a valid "ab" order
    When I send the order in "AB_S" mode
    Then the service result is "S" with code "0"
    And the simulator uses mode "AB_S"
    And response field "abCharged" is JSON true
    And abPayableAmount is 165000 and reported paidAmount is 165000

  # Expectation basis: SIM
  @TC_S0_010_02
  Scenario: TC-S0-010-02 - AB failure: keep AB paid amounts at zero and abCharged=false
    Given a valid "ab" order
    When I send the order in "AB_F" mode
    Then the service result is "F" with code "5001"
    And response field "abCharged" is JSON false
    And abPayableAmount is 165000 and reported paidAmount is 0

  # Expectation basis: SIM
  @TC_S0_010_03
  Scenario: TC-S0-010-03 - Mixed payment after AB failure: keep the paid bank member unchanged
    Given a valid "ab" order
    And the payment has a paid bank member and an unpaid AB member
    When I send the order in "AB_F" mode
    Then the service result is "F" with code "5001"
    And response field "abCharged" is JSON false
    And the mixed payment members stay the same

  # Expectation basis: SIM
  @TC_S0_010_04 @zero
  Scenario: TC-S0-010-04 - Free order: return ZERO_S success without reporting a charge
    Given a valid "zero" order
    When I send the order in "ZERO_S" mode
    Then the service result is "S" with code "0"
    And response field "abCharged" is JSON false
    And all reported payment amounts are zero

  # Expectation basis: QA
  @TC_S0_010_05 @validation
  Scenario Outline: TC-S0-010-05 - Zero AB payable: reject an all-zero order in ordinary AB_S and AB_F modes
    Given a valid "ab" order
    And every amount is zero
    When I send the order in "<mode>" mode
    Then the request gets a clear validation error

    Examples:
      | mode |
      | AB_S |
      | AB_F |

  # Expectation basis: SIM; ZERO_S returns zero payment amounts regardless of positive input.
  @TC_S0_010_06 @zero
  Scenario Outline: TC-S0-010-06 - Positive ZERO_S input: return success with zero payment amounts and no charge
    Given a valid "zero" order
    And ZERO_S amount field "<field>" is 1
    When I send the order in "ZERO_S" mode
    Then the service result is "S" with code "0"
    And the simulator uses mode "ZERO_S"
    And all reported payment amounts are zero
    And the order and subscriber fields stay the same

    Examples:
      | field                                       |
      | amountDetails.totalAmount                   |
      | amountDetails.discountAmount                |
      | amountDetails.taxAmount                     |
      | amountDetails.totalPaidAmount               |
      | amountDetails.bankPaidAmount                |
      | amountDetails.walletPaidAmount              |
      | amountDetails.loanPaidAmount                |
      | amountDetails.mainAccountPaidAmount         |
      | amountDetails.loyaltyPointsAmount           |
      | amountDetails.revertedAmount                |
      | abPayableAmount                             |
      | paymentDetails.paidAmount                   |
      | paymentDetails.paymentMembers[0].paidAmount |
      | FULL_POSITIVE_AB                            |

  # Expectation basis: SIM; ZERO_S returns zero payment amounts regardless of negative input.
  @TC_S0_010_07 @zero
  Scenario Outline: TC-S0-010-07 - Negative ZERO_S input: return success with zero payment amounts and no charge
    Given a valid "zero" order
    And ZERO_S amount field "<field>" is -1
    When I send the order in "ZERO_S" mode
    Then the service result is "S" with code "0"
    And the simulator uses mode "ZERO_S"
    And all reported payment amounts are zero
    And the order and subscriber fields stay the same

    Examples:
      | field                                       |
      | amountDetails.totalAmount                   |
      | amountDetails.discountAmount                |
      | amountDetails.taxAmount                     |
      | amountDetails.totalPaidAmount               |
      | amountDetails.bankPaidAmount                |
      | amountDetails.walletPaidAmount              |
      | amountDetails.loanPaidAmount                |
      | amountDetails.mainAccountPaidAmount         |
      | amountDetails.loyaltyPointsAmount           |
      | amountDetails.revertedAmount                |
      | abPayableAmount                             |
      | paymentDetails.paidAmount                   |
      | paymentDetails.paymentMembers[0].paidAmount |

