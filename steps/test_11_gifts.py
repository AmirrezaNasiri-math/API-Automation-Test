import allure
from pytest_bdd import given, parsers, scenarios, then

from helpers.assertions import assert_json_response
from helpers.payloads import add_gift_items


scenarios("../features/TS_S0_011_gifts.feature")


# Test cases using this step:
# TC-S0-011-02, TC-S0-011-03, TC-S0-011-04, TC-S0-011-05
# TC-S0-011-06
@given('the request includes two gift items')
@allure.step('Given the request includes two gift items')
def two_gift_recipients(payload):
    add_gift_items(payload)


# Test cases using this step:
# TC-S0-011-04
@given(parsers.parse('the optional parent offerCode is {state}'))
@allure.step('Given the optional parent offerCode is {state}')
def optional_parent_offer(payload, state):
    if state == "null":
        payload["offerCode"] = None
    else:
        payload.pop("offerCode", None)


# Test cases using this step:
# TC-S0-011-01
@then(parsers.parse('the created gift items have status "{status}" and code "{code}"'))
@allure.step('Then the created gift items have status "{status}" and code "{code}"')
def generated_gift_recipients(response, status, code):
    body = assert_json_response(response, 200)
    assert body["fulfillmentStatus"] == status
    assert body["activationDetails"]
    for item in body["activationDetails"]:
        assert item["status"] == status
        assert item["statusCode"] == code
        for field in ["serviceMsisdn", "offerCode", "fulfillmentReferenceId"]:
            assert isinstance(item[field], str) and item[field]


# Test cases using this step:
# TC-S0-011-02
@then('both gift items keep their input details')
@allure.step('Then both gift items keep their input details')
def original_gift_details(response, payload):
    items = response.json()["activationDetails"]
    assert len(items) == 2
    for index in range(2):
        for field in ["serviceName", "serviceMsisdn", "offerCode", "amount"]:
            assert items[index][field] == payload["activationDetails"][index][field]
        reference = items[index]["fulfillmentReferenceId"]
        assert isinstance(reference, str) and reference


# Test cases using this step:
# TC-S0-011-02, TC-S0-011-03
@then(parsers.parse('gift item results are "{first}" and "{second}"'))
@allure.step('Then gift item results are "{first}" and "{second}"')
def gift_outcomes(response, first, second):
    items = response.json()["activationDetails"]
    assert len(items) == 2
    codes = {"S": "0", "F": "5004"}
    for index, expected in enumerate([first, second]):
        assert items[index]["status"] == expected
        assert items[index]["statusCode"] == codes[expected]


# Test cases using this step:
# TC-S0-011-03
@then('each gift item has a nonempty fulfillmentReferenceId')
@allure.step('Then each gift item has a nonempty fulfillmentReferenceId')
def gift_references(response):
    for item in response.json()["activationDetails"]:
        reference = item["fulfillmentReferenceId"]
        assert isinstance(reference, str) and reference


# Test cases using this step:
# TC-S0-011-04
@then(parsers.parse('the parent offerCode is missing and item offers stay filled in mode "{mode}"'))
@allure.step('Then the parent offerCode is missing and item offers stay filled in mode "{mode}"')
def gift_offers_without_parent(response, mode):
    body = assert_json_response(response, 200)
    assert body["fulfillmentStatus"] == mode
    assert "offerCode" not in body
    assert len(body["activationDetails"]) == 2
    for item in body["activationDetails"]:
        assert isinstance(item["offerCode"], str) and item["offerCode"]
