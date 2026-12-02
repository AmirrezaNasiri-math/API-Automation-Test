import time
from concurrent.futures import ThreadPoolExecutor

import allure
import pytest
import requests
from pytest_bdd import given, scenarios, then, when

from config import CONNECT_TIMEOUT, FU_PATH, SERVER_HANG_SECONDS
from helpers.api import send_fu, wait_for_received_order
from helpers.assertions import assert_fulfillment, assert_identity, assert_json_response
from helpers.payloads import make_payload
from helpers.report import attach_json, attach_response


scenarios("../features/TS_S0_012_timeouts.feature")


def send_background_timeout(server_url, payload):
    # Give the background call its own Session; never share api_session across threads.
    with requests.Session() as session:
        session.trust_env = False
        return session.post(
            server_url + FU_PATH,
            json=payload,
            headers={"Content-Type": "application/json", "X-Stub-Mode": "TIMEOUT"},
            timeout=(CONNECT_TIMEOUT, 6),
        )


@pytest.fixture
def background_executor():
    # The executor waits for its request during cleanup, including after a failed assert.
    with ThreadPoolExecutor(max_workers=1) as executor:
        yield executor


# Test cases using this step:
# TC-S0-012-01
@when('I send TIMEOUT with a client read timeout of 1 second', target_fixture="client_timeout_result")
@allure.step('When I send TIMEOUT with a client read timeout of 1 second')
def one_second_timeout(api_session, server_url, payload):
    start = time.monotonic()
    response = None
    caught_error = None
    try:
        response = send_fu(api_session, server_url, payload, mode="TIMEOUT", timeout=(CONNECT_TIMEOUT, 1))
    except requests.exceptions.RequestException as error:
        caught_error = error
    return {"response": response, "error": caught_error, "elapsed": time.monotonic() - start}


# Test cases using this step:
# TC-S0-012-01
@then('the client gets a read timeout before the server finishes waiting')
@allure.step('Then the client gets a read timeout before the server finishes waiting')
def client_read_timeout(client_timeout_result):
    assert isinstance(client_timeout_result["error"], requests.exceptions.ReadTimeout)
    assert client_timeout_result["response"] is None
    assert client_timeout_result["elapsed"] < SERVER_HANG_SECONDS


# Test cases using this step:
# TC-S0-012-02
@given('a separate TIMEOUT request is still waiting', target_fixture="pending_timeout")
@allure.step('Given a separate TIMEOUT request is still waiting')
def pending_timeout_order(api_session, server_url, background_executor):
    payload = make_payload("ba")
    attach_json("Background TIMEOUT request", payload)
    future = background_executor.submit(send_background_timeout, server_url, payload)
    wait_for_received_order(api_session, server_url, payload["orderId"])
    assert not future.done(), "The TIMEOUT request must still be pending before the second send."
    return future


# Test cases using this step:
# TC-S0-012-02
@when('I send a separate S order while the first request is waiting', target_fixture="concurrent_result")
@allure.step('When I send a separate S order while the first request is waiting')
def independent_s_order(api_session, server_url, payload, pending_timeout):
    response = send_fu(api_session, server_url, payload, mode="S")
    # Capture this immediately; report rendering must not change the observation time.
    still_pending = not pending_timeout.done()
    return {"response": response, "first_still_pending": still_pending}


# Test cases using this step:
# TC-S0-012-02
@then('the S response matches the second order')
@allure.step('Then the S response matches the second order')
def independent_s_response(concurrent_result, payload):
    body = assert_fulfillment(concurrent_result["response"], "S")
    assert_identity(body, payload)
    assert body["paymentDetails"] == payload["paymentDetails"]


# Test cases using this step:
# TC-S0-012-02
@then('the S response arrived before the first request finished')
@allure.step('Then the S response arrived before the first request finished')
def second_request_did_not_wait(concurrent_result):
    assert concurrent_result["first_still_pending"], "S waited for the complete TIMEOUT hang."


# Test cases using this step:
# TC-S0-012-02
@then('the first request later returns the simulated timeout')
@allure.step('Then the first request later returns the simulated timeout')
def background_timeout_result(pending_timeout):
    response = pending_timeout.result(timeout=6)
    attach_response(response)
    assert assert_json_response(response, 504)["error"] == "simulated_timeout"


# Test cases using this step:
# TC-S0-012-03
@when('I send TIMEOUT with a client read timeout of 5 seconds', target_fixture="response")
@allure.step('When I send TIMEOUT with a client read timeout of 5 seconds')
def wait_for_server_timeout(api_session, server_url, payload):
    return send_fu(api_session, server_url, payload, mode="TIMEOUT", timeout=(CONNECT_TIMEOUT, 5))


# Test cases using this step:
# TC-S0-012-03
@then('the timeout response is not the normal F service result')
@allure.step('Then the timeout response is not the normal F service result')
def timeout_is_not_fulfillment_failure(response):
    assert response.json().get("fulfillmentStatus") != "F"
