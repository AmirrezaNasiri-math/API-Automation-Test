from pytest_bdd import scenarios


# Every Examples row starts with a fresh payload; no field is silently repaired.
scenarios("../features/TS_S0_005_required_and_null_fields.feature")
