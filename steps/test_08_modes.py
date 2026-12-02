import json

import allure
import pytest
from pytest_bdd import given, parsers, scenarios, then, when

from helpers.api import send_fu, send_request
from helpers.assertions import assert_fulfillment, assert_json_response


scenarios("../features/TS_S0_008_modes.feature")
pytestmark = pytest.mark.usefixtures("reset_default_mode")


# Test cases using this step:
# TC-S0-008-01, TC-S0-008-02, TC-S0-008-03, TC-S0-008-06
@given(parsers.parse('the default simulator mode is "{mode}"'))
@allure.step('Given the default simulator mode is "{mode}"')
def set_default_mode(api_session, server_url, mode):
    response = send_request(api_session, "PUT", server_url + "/simulator/default-mode", payload={"mode": mode})
    assert assert_json_response(response, 200)["default_mode"] == mode

# Test cases using this step:
# TC-S0-008-01
@when('I read the default mode and send the order without a mode header or query', target_fixture="default_results")
@allure.step('When I read the default mode and send the order without a mode header or query')
def use_default_mode(api_session, server_url, payload):
    settings = send_request(api_session, "GET", server_url + "/simulator/default-mode")
    response = send_fu(api_session, server_url, payload, mode=None)
    return {"settings": settings, "response": response}


# Test cases using this step:
# TC-S0-008-01
@then(parsers.parse('the saved default and service result both use "{mode}"'))
@allure.step('Then the saved default and service result both use "{mode}"')
def check_default_mode(default_results, mode):
    assert assert_json_response(default_results["settings"], 200)["default_mode"] == mode
    assert_fulfillment(default_results["response"], mode)


# Test cases using this step:
# TC-S0-008-02
@when(parsers.parse('I send a mode header "{header}" with query mode "{query}"'), target_fixture="response")
@allure.step('When I send a mode header "{header}" with query mode "{query}"')
def competing_modes(api_session, server_url, payload, header, query):
    return send_fu(api_session, server_url, payload, mode=header, params={"mode": query})


# Test cases using this step:
# TC-S0-008-03
@when(parsers.parse('I send query mode "{mode}" with a "{header_state}" mode header'), target_fixture="response")
@allure.step('When I send query mode "{mode}" with a "{header_state}" mode header')
def query_mode(api_session, server_url, payload, mode, header_state):
    headers = {}
    if header_state == "empty":
        headers["X-Stub-Mode"] = ""
    return send_fu(api_session, server_url, payload, mode=None, headers=headers, params={"mode": mode})


# Test cases using this step:
# TC-S0-008-04, TC-S0-008-05
@when(parsers.parse('I send mode JSON {value} through the {transport}'), target_fixture="response")
@allure.step('When I send mode JSON {value} through the {transport}')
def mode_transport(api_session, server_url, payload, value, transport):
    mode = json.loads(value)
    if transport == "query":
        # Requests rejects leading whitespace in HTTP headers before sending.
        return send_fu(api_session, server_url, payload, mode=None, params={"mode": mode})
    return send_fu(api_session, server_url, payload, mode=mode)


# Test cases using this step:
# TC-S0-008-06
@when(parsers.parse('I update the default mode to "{mode}"'), target_fixture="response")
@allure.step('When I update the default mode to "{mode}"')
def update_default(api_session, server_url, mode):
    return send_request(api_session, "PUT", server_url + "/simulator/default-mode", payload={"mode": mode})


# Test cases using this step:
# TC-S0-008-06
@then(parsers.parse('the default simulator mode stays "{mode}"'))
@allure.step('Then the default simulator mode stays "{mode}"')
def unchanged_default(api_session, server_url, mode):
    response = send_request(api_session, "GET", server_url + "/simulator/default-mode")
    assert assert_json_response(response, 200)["default_mode"] == mode


# Test cases using this step:
# TC-S0-008-06
@when('I send the order without a mode header or query', target_fixture="response")
@allure.step('When I send the order without a mode header or query')
def no_mode_override(api_session, server_url, payload):
    return send_fu(api_session, server_url, payload, mode=None)
