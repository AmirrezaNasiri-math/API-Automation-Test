import json

import allure
from pytest_bdd import given, parsers, scenarios, then

from helpers.api import send_request
from helpers.assertions import assert_json_response, assert_number, assert_preserved_or_rejected
from helpers.payloads import set_bank_amount


scenarios("../features/TS_S0_007_amounts.feature")


# Test cases using this step:
# TC-S0-007-04
@given('unused bank payment parts are zero and the total is above zero')
@allure.step('Given unused bank payment parts are zero and the total is above zero')
def zero_unused_components(payload):
    for field in ["walletPaidAmount", "loanPaidAmount", "mainAccountPaidAmount", "loyaltyPointsAmount"]:
        assert payload["amountDetails"][field] == 0
    assert payload["amountDetails"]["totalPaidAmount"] > 0


# Test cases using this step:
# TC-S0-007-05, TC-S0-007-09, TC-S0-007-10
@given(parsers.parse('the bank amounts match a total of {amount}'))
@allure.step('Given the bank amounts match a total of {amount}')
def coherent_bank_amount(payload, amount):
    set_bank_amount(payload, json.loads(amount))


# Test cases using this step:
# TC-S0-007-09, TC-S0-007-10
@then(parsers.parse('the amount {amount} stays exact or gets a clear limit error'))
@allure.step('Then the amount {amount} stays exact or gets a clear limit error')
def preserved_numeric_value(response, amount):
    assert_preserved_or_rejected(response, json.loads(amount))


# Test cases using this step:
# TC-S0-007-09
@then('an accepted large integer is saved without losing digits')
@allure.step('Then an accepted large integer is saved without losing digits')
def exact_large_integer(api_session, server_url, payload, response):
    if response.status_code == 200 and response.json().get("fulfillmentStatus") == "S":
        evidence = send_request(api_session, "GET", server_url + "/simulator/last-request")
        body = assert_json_response(evidence, 200)
        assert body["body"]["orderId"] == payload["orderId"]
        assert_number(body["body"]["amountDetails"]["totalAmount"], 10 ** 30)
