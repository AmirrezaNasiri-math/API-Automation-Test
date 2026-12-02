import json

import allure
from pytest_bdd import parsers, scenarios, then, when

from config import FU_PATH
from helpers.api import send_request
from helpers.assertions import assert_json_response


scenarios("../features/TS_S0_001_api_basics.feature")


# Test cases using this step:
# TC-S0-001-01
@when('I read health and the available modes', target_fixture="discovery_responses")
@allure.step('When I read health and the available modes')
def read_discovery(api_session, server_url):
    health = send_request(api_session, "GET", server_url + "/health")
    modes = send_request(api_session, "GET", server_url + "/simulator/modes")
    return {"health": health, "modes": modes}


# Test cases using this step:
# TC-S0-001-01
@then('health and modes match the simulator settings')
@allure.step('Then health and modes match the simulator settings')
def check_discovery(discovery_responses):
    health = assert_json_response(discovery_responses["health"], 200)
    assert health["status"] == "UP"
    assert health["service"] == "fu-v3-simulator"
    assert health["version"] == "3.0"
    assert health["path"] == FU_PATH

    modes = assert_json_response(discovery_responses["modes"], 200)
    assert modes["path"] == FU_PATH
    assert "S" in modes["modes"]
    assert "F" in modes["modes"]


# Test cases using this step:
# TC-S0-001-02
@when('I post the order to an unknown FU path', target_fixture="response")
@allure.step('When I post the order to an unknown FU path')
def wrong_path(api_session, server_url, payload):
    return send_request(api_session, "POST", server_url + FU_PATH + "-unknown", payload=payload)


# Test cases using this step:
# TC-S0-001-03
@when('I use GET on the FU path', target_fixture="response")
@allure.step('When I use GET on the FU path')
def wrong_method(api_session, server_url):
    return send_request(api_session, "GET", server_url + FU_PATH)


# Test cases using this step:
# TC-S0-001-04
@when(parsers.parse('I post broken JSON named "{sample}"'), target_fixture="response")
@allure.step('When I post broken JSON named "{sample}"')
def malformed_json(api_session, server_url, sample):
    bodies = {"truncated": '{"orderId":', "trailing-comma": '{"orderId":"QA",}'}
    return send_request(api_session, "POST", server_url + FU_PATH, raw_body=bodies[sample])


# Test cases using this step:
# TC-S0-001-05
@when(parsers.parse('I post {value} as the whole JSON body'), target_fixture="response")
@allure.step('When I post {value} as the whole JSON body')
def non_object_json(api_session, server_url, value):
    # Decode once to ensure the Examples cell is a valid JSON value.
    raw_body = json.dumps(json.loads(value))
    return send_request(api_session, "POST", server_url + FU_PATH, raw_body=raw_body)


# Test cases using this step:
# TC-S0-001-05
@then('the error message says the JSON body must be an object')
@allure.step('Then the error message says the JSON body must be an object')
def object_error(response):
    assert "object" in response.json()["message"].lower()
