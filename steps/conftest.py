"""Small steps shared by more than one Feature."""

import json

import allure
from pytest_bdd import given, parsers, then, when

from config import FU_PATH
from helpers.api import send_fu, send_request
from helpers.assertions import assert_identity, assert_json_response, assert_number, assert_validation_error
from helpers.payloads import get_value, make_payload, remove_value, set_value, zero_all_money


# Test cases using this step:
# TC-S0-001-01, TC-S0-001-02, TC-S0-001-03, TC-S0-001-04
# TC-S0-001-05, TC-S0-002-01, TC-S0-002-02, TC-S0-003-01
# TC-S0-003-02, TC-S0-004-01, TC-S0-004-02, TC-S0-004-03
# TC-S0-005-01, TC-S0-005-02, TC-S0-005-03, TC-S0-005-04
# TC-S0-005-05, TC-S0-006-01, TC-S0-006-02, TC-S0-006-03
# TC-S0-006-04, TC-S0-006-05, TC-S0-006-06, TC-S0-007-01
# TC-S0-007-02, TC-S0-007-03, TC-S0-007-04, TC-S0-007-05
# TC-S0-007-06, TC-S0-007-07, TC-S0-007-08, TC-S0-007-09
# TC-S0-007-10, TC-S0-007-11, TC-S0-008-01, TC-S0-008-02
# TC-S0-008-03, TC-S0-008-04, TC-S0-008-05, TC-S0-008-06
# TC-S0-009-01, TC-S0-010-01, TC-S0-010-02, TC-S0-010-03
# TC-S0-010-04, TC-S0-010-05, TC-S0-010-06, TC-S0-010-07
# TC-S0-011-01, TC-S0-011-02, TC-S0-011-03, TC-S0-011-04
# TC-S0-011-05, TC-S0-011-06
@given('the normal COM simulator is ready', target_fixture="server_url")
@allure.step('Given the normal COM simulator is ready')
def normal_simulator(base_url):
    return base_url


# Test cases using this step:
# TC-S0-009-02, TC-S0-009-03, TC-S0-009-04, TC-S0-009-05
@given('the COM simulator with authentication on is ready', target_fixture="server_url")
@allure.step('Given the COM simulator with authentication on is ready')
def auth_simulator(auth_base_url):
    return auth_base_url


# Test cases using this step:
# TC-S0-012-01, TC-S0-012-02, TC-S0-012-03
@given('the COM simulator with a short timeout is ready', target_fixture="server_url")
@allure.step('Given the COM simulator with a short timeout is ready')
def timeout_simulator(timeout_base_url):
    return timeout_base_url


# Test cases using this step:
# TC-S0-001-02, TC-S0-002-01, TC-S0-002-02, TC-S0-003-01
# TC-S0-003-02, TC-S0-004-01, TC-S0-005-01, TC-S0-005-02
# TC-S0-005-03, TC-S0-005-04, TC-S0-005-05, TC-S0-006-01
# TC-S0-006-02, TC-S0-006-03, TC-S0-006-04, TC-S0-006-05
# TC-S0-006-06, TC-S0-007-01, TC-S0-007-02, TC-S0-007-03
# TC-S0-007-04, TC-S0-007-05, TC-S0-007-06, TC-S0-007-07
# TC-S0-007-08, TC-S0-007-09, TC-S0-007-10, TC-S0-007-11
# TC-S0-008-01, TC-S0-008-02, TC-S0-008-03, TC-S0-008-04
# TC-S0-008-05, TC-S0-008-06, TC-S0-009-01, TC-S0-009-02
# TC-S0-009-03, TC-S0-009-04, TC-S0-010-01, TC-S0-010-02
# TC-S0-010-03, TC-S0-010-04, TC-S0-010-05, TC-S0-010-06
# TC-S0-010-07, TC-S0-011-01, TC-S0-011-02, TC-S0-011-03
# TC-S0-011-04, TC-S0-011-05, TC-S0-011-06, TC-S0-012-01
# TC-S0-012-02, TC-S0-012-03
@given(parsers.parse('a valid "{sample}" order'), target_fixture="payload")
@allure.step('Given a valid "{sample}" order')
def valid_order(sample):
    return make_payload(sample)


# Test cases using this step:
# TC-S0-004-01, TC-S0-005-02, TC-S0-005-03, TC-S0-005-05
# TC-S0-006-01, TC-S0-006-02, TC-S0-006-03, TC-S0-006-04
# TC-S0-006-05, TC-S0-006-06, TC-S0-007-01, TC-S0-007-02
# TC-S0-007-03, TC-S0-007-06, TC-S0-007-07, TC-S0-007-08
# TC-S0-011-05, TC-S0-011-06, TC-S0-012-02
@given(parsers.parse('field "{field}" is set to JSON {value}'))
@allure.step('Given field "{field}" is set to JSON {value}')
def change_field(payload, field, value):
    set_value(payload, field, json.loads(value))


# Test cases using this step:
# TC-S0-005-01, TC-S0-005-04
@given(parsers.parse('required field "{field}" is missing'))
@allure.step('Given required field "{field}" is missing')
def omit_field(payload, field):
    if field == "EMPTY_OBJECT":
        payload.clear()
    else:
        remove_value(payload, field)


# Test cases using this step:
# TC-S0-007-11, TC-S0-010-05
@given('every amount is zero')
@allure.step('Given every amount is zero')
def zero_money(payload):
    zero_all_money(payload)


# Test cases using this step:
# TC-S0-003-02
@given('the input payment status is successful')
@allure.step('Given the input payment status is successful')
def successful_payment_input(payload):
    assert payload["status"] == "0"
    assert payload["statusDesc"] == "SUCCESS"


# Test cases using this step:
# TC-S0-002-01, TC-S0-002-02, TC-S0-003-01, TC-S0-003-02
# TC-S0-004-01, TC-S0-005-01, TC-S0-005-02, TC-S0-005-03
# TC-S0-005-04, TC-S0-005-05, TC-S0-006-01, TC-S0-006-02
# TC-S0-006-03, TC-S0-006-04, TC-S0-006-05, TC-S0-006-06
# TC-S0-007-01, TC-S0-007-02, TC-S0-007-03, TC-S0-007-04
# TC-S0-007-05, TC-S0-007-06, TC-S0-007-07, TC-S0-007-08
# TC-S0-007-09, TC-S0-007-10, TC-S0-007-11, TC-S0-010-01
# TC-S0-010-02, TC-S0-010-03, TC-S0-010-04, TC-S0-010-05
# TC-S0-010-06, TC-S0-010-07, TC-S0-011-01, TC-S0-011-02
# TC-S0-011-03, TC-S0-011-04, TC-S0-011-05, TC-S0-011-06
# TC-S0-012-03
@when(parsers.parse('I send the order in "{mode}" mode'), target_fixture="response")
@allure.step('When I send the order in "{mode}" mode')
def send_order(api_session, server_url, payload, mode):
    return send_fu(api_session, server_url, payload, mode=mode)


# Test cases using this step:
# TC-S0-001-02, TC-S0-001-03, TC-S0-001-04, TC-S0-001-05
# TC-S0-008-05, TC-S0-008-06, TC-S0-009-03, TC-S0-009-04
# TC-S0-009-05, TC-S0-012-03
@then(parsers.parse('the response is JSON with HTTP {status:d}'))
@allure.step('Then the response is JSON with HTTP {status}')
def response_status(response, status):
    assert_json_response(response, status)


# Test cases using this step:
# TC-S0-002-01, TC-S0-002-02, TC-S0-003-01, TC-S0-003-02
# TC-S0-004-01, TC-S0-007-04, TC-S0-007-05, TC-S0-008-02
# TC-S0-008-03, TC-S0-008-04, TC-S0-008-06, TC-S0-009-01
# TC-S0-009-02, TC-S0-010-01, TC-S0-010-02, TC-S0-010-03
# TC-S0-010-04, TC-S0-010-06, TC-S0-010-07, TC-S0-011-02
# TC-S0-011-03, TC-S0-012-03
@then(parsers.parse('the service result is "{status}" with code "{code}"'))
@allure.step('Then the service result is "{status}" with code "{code}"')
def fulfillment_status(response, status, code):
    body = assert_json_response(response, 200)
    assert response.headers.get("X-Simulator") == "fu-v3"
    assert body["fulfillmentStatus"] == status
    assert body["statusCode"] == code
    descriptions = {"S": "SUCCESS", "F": "FULFILLMENT_FAILED", "I": "PARTIAL_FULFILLMENT"}
    assert body["statusDesc"] == descriptions[status]


# Test cases using this step:
# TC-S0-002-01, TC-S0-002-02, TC-S0-003-01, TC-S0-003-02
# TC-S0-004-01, TC-S0-008-02, TC-S0-008-03, TC-S0-008-04
# TC-S0-008-06, TC-S0-010-01, TC-S0-010-06, TC-S0-010-07
@then(parsers.parse('the simulator uses mode "{mode}"'))
@allure.step('Then the simulator uses mode "{mode}"')
def effective_mode(response, mode):
    assert response.headers.get("X-Stub-Mode-Effective") == mode


# Test cases using this step:
# TC-S0-001-02, TC-S0-001-03, TC-S0-001-04, TC-S0-001-05
# TC-S0-002-01, TC-S0-002-02, TC-S0-003-01, TC-S0-003-02
# TC-S0-007-04, TC-S0-007-05, TC-S0-008-05, TC-S0-008-06
# TC-S0-009-03, TC-S0-009-04, TC-S0-009-05, TC-S0-010-01
# TC-S0-010-02, TC-S0-010-03, TC-S0-010-04, TC-S0-012-03
@then(parsers.parse('response field "{field}" is JSON {value}'))
@allure.step('Then response field "{field}" is JSON {value}')
def response_field(response, field, value):
    actual = get_value(response.json(), field)
    expected = json.loads(value)
    if type(expected) in (int, float):
        assert_number(actual, expected)
    else:
        assert type(actual) is type(expected), "Wrong JSON type for " + field
        assert actual == expected, "Wrong response value for " + field


# Test cases using this step:
# TC-S0-001-03
@then(parsers.parse('the response has no "{field}" field'))
@allure.step('Then the response has no "{field}" field')
def absent_response_field(response, field):
    assert field not in response.json()


# Test cases using this step:
# TC-S0-001-02
@then('response field "expected" is the configured FU path')
@allure.step('Then response field "expected" is the configured FU path')
def configured_path(response):
    assert response.json()["expected"] == FU_PATH


# Test cases using this step:
# TC-S0-001-02, TC-S0-001-04, TC-S0-009-03
@then('the response does not report service success')
@allure.step('Then the response does not report service success')
def no_success(response):
    assert response.json().get("fulfillmentStatus") not in ("S", "I")


# Test cases using this step:
# TC-S0-001-03, TC-S0-001-04, TC-S0-008-05
@then('the simulator remains healthy')
@allure.step('Then the simulator remains healthy')
def still_healthy(api_session, server_url):
    health = send_request(api_session, "GET", server_url + "/health")
    assert assert_json_response(health, 200)["status"] == "UP"


# Test cases using this step:
# TC-S0-008-05
@then(parsers.parse('the error message contains "{text}"'))
@allure.step('Then the error message contains "{text}"')
def error_message(response, text):
    assert text in response.json()["message"]


# Test cases using this step:
# TC-S0-004-01, TC-S0-010-06, TC-S0-010-07, TC-S0-012-03
@then('the order and subscriber fields stay the same')
@allure.step('Then the order and subscriber fields stay the same')
def same_identity(response, payload):
    assert_identity(response.json(), payload)


# Test cases using this step:
# TC-S0-002-02, TC-S0-003-02, TC-S0-007-04
@then('the bank payment data stays the same')
@allure.step('Then the bank payment data stays the same')
def same_bank_payment(response, payload):
    body = response.json()
    assert body["paymentDetails"] == payload["paymentDetails"]
    assert body["paymentDetails"]["paymentId"] == "BA"


# Test cases using this step:
# TC-S0-005-01, TC-S0-005-02, TC-S0-005-03, TC-S0-005-04
# TC-S0-005-05, TC-S0-006-01, TC-S0-006-02, TC-S0-006-03
# TC-S0-006-04, TC-S0-006-05, TC-S0-006-06, TC-S0-007-01
# TC-S0-007-02, TC-S0-007-03, TC-S0-007-06, TC-S0-007-07
# TC-S0-007-08, TC-S0-007-11, TC-S0-010-05, TC-S0-011-05
# TC-S0-011-06
@then('the request gets a clear validation error')
@allure.step('Then the request gets a clear validation error')
def rejected_input(response):
    assert_validation_error(response)
