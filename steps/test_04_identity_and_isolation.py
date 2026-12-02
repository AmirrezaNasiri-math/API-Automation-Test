import allure
from pytest_bdd import given, parsers, scenarios, then, when

from config import FU_PATH
from helpers.api import send_fu, send_request
from helpers.assertions import assert_fulfillment, assert_identity, assert_json_response
from helpers.payloads import make_payload, set_bank_amount


scenarios("../features/TS_S0_004_identity_and_isolation.feature")


# Test cases using this step:
# TC-S0-004-02, TC-S0-004-03
@given('two separate bank orders with different IDs and amounts', target_fixture="orders")
@allure.step('Given two separate bank orders with different IDs and amounts')
def independent_orders():
    first = make_payload("ba")
    second = make_payload("ba")
    first["msisdn"] = "9350000001"
    second["msisdn"] = "9350000002"
    second["channel"] = "QA_SECOND_CHANNEL"
    set_bank_amount(second, 200000, tax=20000)
    return [first, second]


# Test cases using this step:
# TC-S0-004-02
@when(parsers.parse('I send the two orders in "{first}" then "{second}" modes'), target_fixture="order_results")
@allure.step('When I send the two orders in "{first}" then "{second}" modes')
def send_two_orders(api_session, server_url, orders, first, second):
    results = []
    for payload, mode in zip(orders, [first, second]):
        response = send_fu(api_session, server_url, payload, mode=mode)
        results.append({"response": response, "payload": payload, "mode": mode})
    return results


# Test cases using this step:
# TC-S0-004-02
@then('each response matches its own order and mode')
@allure.step('Then each response matches its own order and mode')
def isolated_responses(order_results):
    for result in order_results:
        body = assert_fulfillment(result["response"], result["mode"])
        assert_identity(body, result["payload"])
        assert body["paymentDetails"] == result["payload"]["paymentDetails"]
    first_id = order_results[0]["response"].json()["orderId"]
    second_id = order_results[1]["response"].json()["orderId"]
    assert first_id != second_id


# Test cases using this step:
# TC-S0-004-03
@when('I send each order in S mode and read the saved latest request', target_fixture="snapshots")
@allure.step('When I send each order in S mode and read the saved latest request')
def capture_latest_requests(api_session, server_url, orders):
    snapshots = []
    for payload in orders:
        response = send_fu(api_session, server_url, payload, mode="S")
        evidence = send_request(api_session, "GET", server_url + "/simulator/last-request")
        snapshots.append({"payload": payload, "response": response, "evidence": evidence})
    return snapshots


# Test cases using this step:
# TC-S0-004-03
@then('each saved request has the correct latest body, channel, headers and path')
@allure.step('Then each saved request has the correct latest body, channel, headers and path')
def latest_request_evidence(snapshots):
    for snapshot in snapshots:
        assert_fulfillment(snapshot["response"], "S")
        body = assert_json_response(snapshot["evidence"], 200)
        assert body["body"] == snapshot["payload"]
        assert body["body"]["channel"] == snapshot["payload"]["channel"]
        assert body["path"] == FU_PATH
        assert body["mode"] == "S"
        headers = {}
        for key, value in body["headers"].items():
            headers[key.lower()] = value
        assert headers["x-stub-mode"] == "S"
