import allure


def assert_json_response(response, expected_status):
    assert response.status_code == expected_status, response.text
    assert "application/json" in response.headers.get("Content-Type", "").lower()
    body = response.json()
    assert isinstance(body, dict), "The response body must be a JSON object."
    return body


def assert_fulfillment(response, mode):
    body = assert_json_response(response, 200)
    assert body["fulfillmentStatus"] == mode
    assert response.headers.get("X-Stub-Mode-Effective") == mode
    assert response.headers.get("X-Simulator") == "fu-v3"

    if mode == "S":
        assert body["statusCode"] == "0"
        assert body["statusDesc"] == "SUCCESS"
    elif mode == "F":
        assert body["statusCode"] == "5001"
        assert body["statusDesc"] == "FULFILLMENT_FAILED"
    return body


def assert_number(actual, expected):
    # bool is a subclass of int in Python, so use type here.
    assert type(actual) in (int, float), "Amount must be a JSON number, not a boolean or string."
    assert actual == expected


def assert_identity(body, payload):
    fields = ["msisdn", "service", "orderId", "ipsReferenceId", "version"]
    if "offerCode" in payload and payload["offerCode"] is not None:
        fields.append("offerCode")

    for field in fields:
        assert body[field] == payload[field], "Wrong order or subscriber field: " + field
        assert isinstance(body[field], str), "Identity must remain a string: " + field


def assert_validation_error(response):
    assert 200 <= response.status_code < 500, "Expected a clear input error, not a server error."
    assert "application/json" in response.headers.get("Content-Type", "").lower()
    body = response.json()
    assert isinstance(body, dict)
    assert body.get("fulfillmentStatus") not in ("S", "I"), "Bad input was reported as service success."

    error = body.get("error") or body.get("errors") or body.get("validationErrors")
    assert isinstance(error, (str, list, dict)) and error, (
        "Expected clear validation error details. A normal F result is not a validation error."
    )
    assert response.status_code not in (401, 403, 404, 405, 408, 429), (
        "A login, URL, rate-limit or connection error does not prove input validation."
    )
    assert error not in ("unauthorized", "not_found", "simulated_timeout")
    assert not (body.get("fulfillmentStatus") == "F" and body.get("statusCode") == "5001"), (
        "The normal F sample is not a validation response."
    )
    allure.attach(
        "Bad input was rejected. Check the field-specific error before saying which rule rejected it.",
        name="What this rejection proves",
        attachment_type=allure.attachment_type.TEXT,
    )
    return body


def assert_preserved_or_rejected(response, expected_amount):
    if response.status_code == 200 and response.json().get("fulfillmentStatus") == "S":
        body = assert_fulfillment(response, "S")
        assert_number(body["paymentDetails"]["paidAmount"], expected_amount)
        return

    body = assert_validation_error(response)
    # A limit/precision rejection needs an explanation, not an unexplained numeric change.
    detail = body.get("message") or body.get("details") or body.get("errors") or body.get("validationErrors")
    assert detail, "If an amount is rejected, explain the amount limit or allowed decimal places."
