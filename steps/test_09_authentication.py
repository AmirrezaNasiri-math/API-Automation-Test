import allure
from pytest_bdd import given, parsers, scenarios, then, when

from config import AUTHORIZATION, OM_MID
from helpers.api import send_fu, send_request
from helpers.assertions import assert_fulfillment, assert_json_response
from helpers.payloads import make_payload


scenarios("../features/TS_S0_009_authentication.feature")


# Test cases using this step:
# TC-S0-009-01
@when('I send the order without authentication', target_fixture="response")
@allure.step('When I send the order without authentication')
def no_auth(api_session, server_url, payload):
    return send_fu(api_session, server_url, payload)


# Test cases using this step:
# TC-S0-009-02
@when('I send the order with valid authentication', target_fixture="response")
@allure.step('When I send the order with valid authentication')
def valid_auth(api_session, server_url, payload):
    headers = {"Authorization": AUTHORIZATION, "X-MID": OM_MID}
    return send_fu(api_session, server_url, payload, headers=headers)


# Test cases using this step:
# TC-S0-009-03
@when(parsers.parse('I send a "{token_state}" token with the correct MID'), target_fixture="response")
@allure.step('When I send a "{token_state}" token with the correct MID')
def invalid_token(api_session, server_url, payload, token_state):
    headers = {"X-MID": OM_MID}
    if token_state == "wrong":
        headers["Authorization"] = "Bearer wrong"
    return send_fu(api_session, server_url, payload, headers=headers)


# Test cases using this step:
# TC-S0-009-04
@when(parsers.parse('I send a "{mid_state}" MID with the correct token'), target_fixture="response")
@allure.step('When I send a "{mid_state}" MID with the correct token')
def invalid_mid(api_session, server_url, payload, mid_state):
    headers = {"Authorization": AUTHORIZATION}
    if mid_state == "wrong":
        headers["X-MID"] = "wrong"
    return send_fu(api_session, server_url, payload, headers=headers)


# Test cases using this step:
# TC-S0-009-05
@given('the simulator has accepted order A with correct authentication', target_fixture="accepted_order")
@allure.step('Given the simulator has accepted order A with correct authentication')
def accepted_order_a(api_session, server_url):
    payload = make_payload("ba")
    headers = {"Authorization": AUTHORIZATION, "X-MID": OM_MID}
    response = send_fu(api_session, server_url, payload, headers=headers)
    assert_fulfillment(response, "S")
    return payload


# Test cases using this step:
# TC-S0-009-05
@when('I send a different order B with a wrong token', target_fixture="response")
@allure.step('When I send a different order B with a wrong token')
def rejected_order_b(api_session, server_url):
    payload = make_payload("ba")
    headers = {"Authorization": "Bearer wrong", "X-MID": OM_MID}
    return send_fu(api_session, server_url, payload, headers=headers)


# Test cases using this step:
# TC-S0-009-05
@then('the last accepted request still contains order A')
@allure.step('Then the last accepted request still contains order A')
def order_a_is_still_last(api_session, server_url, accepted_order):
    response = send_request(api_session, "GET", server_url + "/simulator/last-request")
    body = assert_json_response(response, 200)
    assert body["body"] == accepted_order
