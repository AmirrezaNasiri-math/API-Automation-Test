import allure
from pytest_bdd import given, parsers, scenarios, then

from helpers.assertions import assert_number
from helpers.payloads import add_mixed_payment, make_payload, set_value
from helpers.zero_payment import assert_zero_payment_amounts


scenarios("../features/TS_S0_010_ab_and_zero.feature")


# Test cases using this step:
# TC-S0-010-03
@given('the payment has a paid bank member and an unpaid AB member')
@allure.step('Given the payment has a paid bank member and an unpaid AB member')
def mixed_payment(payload):
    add_mixed_payment(payload)


# Test cases using this step:
# TC-S0-010-06, TC-S0-010-07
@given(parsers.parse('ZERO_S amount field "{field}" is {amount:d}'))
@allure.step('Given ZERO_S amount field "{field}" is {amount}')
def change_zero_route_amount(payload, field, amount):
    if field == "FULL_POSITIVE_AB":
        payload.clear()
        payload.update(make_payload("ab"))
    else:
        set_value(payload, field, amount)


# Test cases using this step:
# TC-S0-010-01, TC-S0-010-02
@then(parsers.parse('abPayableAmount is {payable:d} and reported paidAmount is {paid:d}'))
@allure.step('Then abPayableAmount is {payable} and reported paidAmount is {paid}')
def account_amounts(response, payable, paid):
    body = response.json()
    assert_number(body["abPayableAmount"], payable)
    assert_number(body["paymentDetails"]["paidAmount"], paid)
    members = body["paymentDetails"]["paymentMembers"]
    assert len(members) == 1
    assert members[0]["paymentId"] == "AB"
    assert_number(members[0]["paidAmount"], paid)


# Test cases using this step:
# TC-S0-010-03
@then('the mixed payment members stay the same')
@allure.step('Then the mixed payment members stay the same')
def same_mixed_members(response, payload):
    body = response.json()
    assert_number(body["paymentDetails"]["paidAmount"], 1000)
    assert body["paymentDetails"]["paymentMembers"] == payload["paymentDetails"]["paymentMembers"]


# Test cases using this step:
# TC-S0-010-04, TC-S0-010-06, TC-S0-010-07
@then('all reported payment amounts are zero')
@allure.step('Then all reported payment amounts are zero')
def zero_payment_response(response):
    assert_zero_payment_amounts(response.json())
