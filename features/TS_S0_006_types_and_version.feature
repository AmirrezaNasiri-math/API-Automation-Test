# One document scenario = one Feature; every child Scenario is a workbook test case.
@bdd @core
Feature: TS-S0-006 - Version and JSON types: Check the exact version value and JSON types. Check IDs, amounts, objects and arrays. Bad types or a wrong version must get a clear error. They must not be returned as a successful service result.
  Scope: standalone COM simulator only; no real NGPG, bank debit or activation.

  Background:
    Given the normal COM simulator is ready

  # Expectation basis: QA
  @TC_S0_006_01 @validation
  Scenario Outline: TC-S0-006-01 - Wrong version: reject values and JSON types other than the string "3.0"
    Given a valid "ba" order
    And field "version" is set to JSON <value>
    When I send the order in "S" mode
    Then the request gets a clear validation error

    Examples:
      | value     |
      | "2.0"     |
      | "4.0"     |
      | "3"       |
      | "3.0 "    |
      | "invalid" |
      | 3.0       |
      | true      |
      | []        |
      | {}        |

  # Expectation basis: QA
  @TC_S0_006_02 @validation
  Scenario Outline: TC-S0-006-02 - Wrong ID type: reject numbers, booleans, arrays and objects in required text fields
    Given a valid "ba" order
    And field "<field>" is set to JSON <value>
    When I send the order in "S" mode
    Then the request gets a clear validation error

    Examples:
      | field          | value |
      | msisdn         | 123   |
      | msisdn         | true  |
      | msisdn         | []    |
      | msisdn         | {}    |
      | service        | 123   |
      | service        | true  |
      | service        | []    |
      | service        | {}    |
      | channel        | 123   |
      | channel        | true  |
      | channel        | []    |
      | channel        | {}    |
      | orderId        | 123   |
      | orderId        | true  |
      | orderId        | []    |
      | orderId        | {}    |
      | ipsReferenceId | 123   |
      | ipsReferenceId | true  |
      | ipsReferenceId | []    |
      | ipsReferenceId | {}    |

  # Expectation basis: QA
  @TC_S0_006_03 @validation
  Scenario Outline: TC-S0-006-03 - Wrong object type: reject non-object amountDetails and paymentDetails without a crash
    Given a valid "ba" order
    And field "<field>" is set to JSON <value>
    When I send the order in "S" mode
    Then the request gets a clear validation error

    Examples:
      | field          | value     |
      | amountDetails  | []        |
      | amountDetails  | "invalid" |
      | amountDetails  | 90000     |
      | amountDetails  | true      |
      | paymentDetails | []        |
      | paymentDetails | "invalid" |
      | paymentDetails | 90000     |
      | paymentDetails | true      |

  # Expectation basis: QA
  @TC_S0_006_04 @validation
  Scenario Outline: TC-S0-006-04 - Wrong amount type: reject text, booleans, arrays and objects without changing them to zero
    Given a valid "<sample>" order
    And field "<field>" is set to JSON <value>
    When I send the order in "<mode>" mode
    Then the request gets a clear validation error

    Examples:
      | sample | field                                       | mode | value   |
      | ba     | amountDetails.totalAmount                   | S    | "99000" |
      | ba     | amountDetails.totalAmount                   | S    | "abc"   |
      | ba     | amountDetails.totalAmount                   | S    | ""      |
      | ba     | amountDetails.totalAmount                   | S    | true    |
      | ba     | amountDetails.totalAmount                   | S    | false   |
      | ba     | amountDetails.totalAmount                   | S    | []      |
      | ba     | amountDetails.totalAmount                   | S    | {}      |
      | ba     | amountDetails.discountAmount                | S    | "99000" |
      | ba     | amountDetails.discountAmount                | S    | "abc"   |
      | ba     | amountDetails.discountAmount                | S    | ""      |
      | ba     | amountDetails.discountAmount                | S    | true    |
      | ba     | amountDetails.discountAmount                | S    | false   |
      | ba     | amountDetails.discountAmount                | S    | []      |
      | ba     | amountDetails.discountAmount                | S    | {}      |
      | ba     | amountDetails.taxAmount                     | S    | "99000" |
      | ba     | amountDetails.taxAmount                     | S    | "abc"   |
      | ba     | amountDetails.taxAmount                     | S    | ""      |
      | ba     | amountDetails.taxAmount                     | S    | true    |
      | ba     | amountDetails.taxAmount                     | S    | false   |
      | ba     | amountDetails.taxAmount                     | S    | []      |
      | ba     | amountDetails.taxAmount                     | S    | {}      |
      | ba     | amountDetails.totalPaidAmount               | S    | "99000" |
      | ba     | amountDetails.totalPaidAmount               | S    | "abc"   |
      | ba     | amountDetails.totalPaidAmount               | S    | ""      |
      | ba     | amountDetails.totalPaidAmount               | S    | true    |
      | ba     | amountDetails.totalPaidAmount               | S    | false   |
      | ba     | amountDetails.totalPaidAmount               | S    | []      |
      | ba     | amountDetails.totalPaidAmount               | S    | {}      |
      | ba     | amountDetails.bankPaidAmount                | S    | "99000" |
      | ba     | amountDetails.bankPaidAmount                | S    | "abc"   |
      | ba     | amountDetails.bankPaidAmount                | S    | ""      |
      | ba     | amountDetails.bankPaidAmount                | S    | true    |
      | ba     | amountDetails.bankPaidAmount                | S    | false   |
      | ba     | amountDetails.bankPaidAmount                | S    | []      |
      | ba     | amountDetails.bankPaidAmount                | S    | {}      |
      | ba     | amountDetails.walletPaidAmount              | S    | "99000" |
      | ba     | amountDetails.walletPaidAmount              | S    | "abc"   |
      | ba     | amountDetails.walletPaidAmount              | S    | ""      |
      | ba     | amountDetails.walletPaidAmount              | S    | true    |
      | ba     | amountDetails.walletPaidAmount              | S    | false   |
      | ba     | amountDetails.walletPaidAmount              | S    | []      |
      | ba     | amountDetails.walletPaidAmount              | S    | {}      |
      | ba     | amountDetails.loanPaidAmount                | S    | "99000" |
      | ba     | amountDetails.loanPaidAmount                | S    | "abc"   |
      | ba     | amountDetails.loanPaidAmount                | S    | ""      |
      | ba     | amountDetails.loanPaidAmount                | S    | true    |
      | ba     | amountDetails.loanPaidAmount                | S    | false   |
      | ba     | amountDetails.loanPaidAmount                | S    | []      |
      | ba     | amountDetails.loanPaidAmount                | S    | {}      |
      | ba     | amountDetails.mainAccountPaidAmount         | S    | "99000" |
      | ba     | amountDetails.mainAccountPaidAmount         | S    | "abc"   |
      | ba     | amountDetails.mainAccountPaidAmount         | S    | ""      |
      | ba     | amountDetails.mainAccountPaidAmount         | S    | true    |
      | ba     | amountDetails.mainAccountPaidAmount         | S    | false   |
      | ba     | amountDetails.mainAccountPaidAmount         | S    | []      |
      | ba     | amountDetails.mainAccountPaidAmount         | S    | {}      |
      | ba     | amountDetails.loyaltyPointsAmount           | S    | "99000" |
      | ba     | amountDetails.loyaltyPointsAmount           | S    | "abc"   |
      | ba     | amountDetails.loyaltyPointsAmount           | S    | ""      |
      | ba     | amountDetails.loyaltyPointsAmount           | S    | true    |
      | ba     | amountDetails.loyaltyPointsAmount           | S    | false   |
      | ba     | amountDetails.loyaltyPointsAmount           | S    | []      |
      | ba     | amountDetails.loyaltyPointsAmount           | S    | {}      |
      | ba     | amountDetails.revertedAmount                | S    | "99000" |
      | ba     | amountDetails.revertedAmount                | S    | "abc"   |
      | ba     | amountDetails.revertedAmount                | S    | ""      |
      | ba     | amountDetails.revertedAmount                | S    | true    |
      | ba     | amountDetails.revertedAmount                | S    | false   |
      | ba     | amountDetails.revertedAmount                | S    | []      |
      | ba     | amountDetails.revertedAmount                | S    | {}      |
      | ba     | paymentDetails.paidAmount                   | S    | "99000" |
      | ba     | paymentDetails.paidAmount                   | S    | "abc"   |
      | ba     | paymentDetails.paidAmount                   | S    | ""      |
      | ba     | paymentDetails.paidAmount                   | S    | true    |
      | ba     | paymentDetails.paidAmount                   | S    | false   |
      | ba     | paymentDetails.paidAmount                   | S    | []      |
      | ba     | paymentDetails.paidAmount                   | S    | {}      |
      | ab     | abPayableAmount                             | AB_S | "99000" |
      | ab     | abPayableAmount                             | AB_S | "abc"   |
      | ab     | abPayableAmount                             | AB_S | ""      |
      | ab     | abPayableAmount                             | AB_S | true    |
      | ab     | abPayableAmount                             | AB_S | false   |
      | ab     | abPayableAmount                             | AB_S | []      |
      | ab     | abPayableAmount                             | AB_S | {}      |
      | ab     | paymentDetails.paymentMembers[0].paidAmount | AB_S | "99000" |
      | ab     | paymentDetails.paymentMembers[0].paidAmount | AB_S | "abc"   |
      | ab     | paymentDetails.paymentMembers[0].paidAmount | AB_S | ""      |
      | ab     | paymentDetails.paymentMembers[0].paidAmount | AB_S | true    |
      | ab     | paymentDetails.paymentMembers[0].paidAmount | AB_S | false   |
      | ab     | paymentDetails.paymentMembers[0].paidAmount | AB_S | []      |
      | ab     | paymentDetails.paymentMembers[0].paidAmount | AB_S | {}      |

  # Expectation basis: QA
  @TC_S0_006_05 @validation
  Scenario Outline: TC-S0-006-05 - Wrong array type: reject non-array activationDetails and paymentMembers values
    Given a valid "ba" order
    And field "<field>" is set to JSON <value>
    When I send the order in "S" mode
    Then the request gets a clear validation error

    Examples:
      | field                         | value |
      | activationDetails             | null  |
      | activationDetails             | "x"   |
      | activationDetails             | 1     |
      | activationDetails             | {}    |
      | paymentDetails.paymentMembers | null  |
      | paymentDetails.paymentMembers | "x"   |
      | paymentDetails.paymentMembers | 1     |
      | paymentDetails.paymentMembers | {}    |

  # Expectation basis: QA
  @TC_S0_006_06 @validation
  Scenario Outline: TC-S0-006-06 - Bad subscriber: reject letters and invalid characters without assuming length limits
    Given a valid "ba" order
    And field "msisdn" is set to JSON <value>
    When I send the order in "S" mode
    Then the request gets a clear validation error

    Examples:
      | value         |
      | "abc"         |
      | "93 50!00000" |

