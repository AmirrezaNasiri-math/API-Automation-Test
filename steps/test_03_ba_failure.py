from pytest_bdd import scenarios


# Payment success in the input must not replace fulfillment failure in the output.
scenarios("../features/TS_S0_003_ba_failure.feature")
