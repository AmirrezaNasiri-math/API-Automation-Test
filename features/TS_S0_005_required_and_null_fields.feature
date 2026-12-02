# One document scenario = one Feature; every child Scenario is a workbook test case.
@bdd @core
Feature: TS-S0-005 - Missing, null and blank fields: Send requests with a required field missing, null or blank. Also check required fields inside amountDetails and paymentDetails. Check which fields are always required, which depend on the payment type, and which can be left out.
  Scope: standalone COM simulator only; no real NGPG, bank debit or activation.

  Background:
    Given the normal COM simulator is ready

  # Expectation basis: QA
  @TC_S0_005_01 @validation
  Scenario Outline: TC-S0-005-01 - Missing root field: reject each required field left out of the request
    Given a valid "ba" order
    And required field "<field>" is missing
    When I send the order in "S" mode
    Then the request gets a clear validation error

    Examples:
      | field          |
      | msisdn         |
      | service        |
      | channel        |
      | ipsReferenceId |
      | orderId        |
      | status         |
      | statusDesc     |
      | version        |
      | amountDetails  |
      | paymentDetails |
      | EMPTY_OBJECT   |

  # Expectation basis: QA
  @TC_S0_005_02 @validation
  Scenario Outline: TC-S0-005-02 - Null root field: reject null in every required top-level field
    Given a valid "ba" order
    And field "<field>" is set to JSON null
    When I send the order in "S" mode
    Then the request gets a clear validation error

    Examples:
      | field          |
      | msisdn         |
      | service        |
      | channel        |
      | ipsReferenceId |
      | orderId        |
      | status         |
      | statusDesc     |
      | version        |
      | amountDetails  |
      | paymentDetails |

  # Expectation basis: QA
  @TC_S0_005_03 @validation
  Scenario Outline: TC-S0-005-03 - Blank text: reject empty or spaces-only required ID, version and payment fields
    Given a valid "ba" order
    And field "<field>" is set to JSON <value>
    When I send the order in "S" mode
    Then the request gets a clear validation error

    Examples:
      | field                      | value |
      | msisdn                     | ""    |
      | msisdn                     | "   " |
      | service                    | ""    |
      | service                    | "   " |
      | channel                    | ""    |
      | channel                    | "   " |
      | ipsReferenceId             | ""    |
      | ipsReferenceId             | "   " |
      | orderId                    | ""    |
      | orderId                    | "   " |
      | status                     | ""    |
      | status                     | "   " |
      | statusDesc                 | ""    |
      | statusDesc                 | "   " |
      | version                    | ""    |
      | version                    | "   " |
      | paymentDetails.paymentId   | ""    |
      | paymentDetails.paymentId   | "   " |
      | paymentDetails.paymentDesc | ""    |
      | paymentDetails.paymentDesc | "   " |

  # Expectation basis: QA
  @TC_S0_005_04 @validation
  Scenario Outline: TC-S0-005-04 - Missing nested field: reject a required amount or bank payment field
    Given a valid "ba" order
    And required field "<field>" is missing
    When I send the order in "S" mode
    Then the request gets a clear validation error

    Examples:
      | field                         |
      | amountDetails.totalAmount     |
      | amountDetails.discountAmount  |
      | amountDetails.taxAmount       |
      | amountDetails.totalPaidAmount |
      | amountDetails.bankPaidAmount  |
      | paymentDetails.paymentId      |
      | paymentDetails.paymentDesc    |
      | paymentDetails.paidAmount     |
      | paymentDetails.paymentMembers |

  # Expectation basis: QA
  @TC_S0_005_05 @validation
  Scenario Outline: TC-S0-005-05 - Null nested field: reject required amounts and payment values, but keep optional-field rules
    Given a valid "<sample>" order
    And field "<field>" is set to JSON null
    When I send the order in "<mode>" mode
    Then the request gets a clear validation error

    Examples:
      | sample | field                         | mode |
      | ba     | amountDetails.totalAmount     | S    |
      | ba     | amountDetails.discountAmount  | S    |
      | ba     | amountDetails.taxAmount       | S    |
      | ba     | amountDetails.totalPaidAmount | S    |
      | ba     | amountDetails.bankPaidAmount  | S    |
      | ba     | paymentDetails.paymentId      | S    |
      | ba     | paymentDetails.paymentDesc    | S    |
      | ba     | paymentDetails.paidAmount     | S    |
      | ab     | abPayableAmount               | AB_S |

