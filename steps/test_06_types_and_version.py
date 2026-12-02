from pytest_bdd import scenarios


# JSON cells preserve types: "99000" differs from 99000, and true differs from 1.
scenarios("../features/TS_S0_006_types_and_version.feature")
