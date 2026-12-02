import json
import time

import allure
import requests

from config import DEFAULT_TIMEOUT, FU_PATH
from helpers.report import attach_json, attach_response


def send_request(session, method, url, payload=None, headers=None,
                 params=None, raw_body=None, timeout=DEFAULT_TIMEOUT):
    request_headers = dict(session.headers)
    if headers is not None:
        request_headers.update(headers)
    attach_json("Request", {
        "method": method,
        "url": url,
        "headers": request_headers,
        "query": params,
        "body": payload,
    })

    if raw_body is not None:
        # Raw bodies are used for intentionally malformed JSON and a literal JSON null.
        try:
            attach_json("Raw JSON body", json.loads(raw_body))
        except ValueError:
            allure.attach(raw_body, name="Raw body", attachment_type=allure.attachment_type.TEXT)

    try:
        if raw_body is not None:
            response = session.request(
                method, url, data=raw_body, headers=headers,
                params=params, timeout=timeout,
            )
        else:
            response = session.request(
                method, url, json=payload, headers=headers,
                params=params, timeout=timeout,
            )
    except requests.exceptions.RequestException as error:
        allure.attach(str(error), name="Request error", attachment_type=allure.attachment_type.TEXT)
        raise

    attach_response(response)
    return response


def send_fu(session, base_url, payload, mode="S", headers=None,
            params=None, timeout=DEFAULT_TIMEOUT):
    request_headers = {}
    if mode is not None:
        request_headers["X-Stub-Mode"] = mode
    if headers is not None:
        request_headers.update(headers)

    return send_request(
        session, "POST", base_url + FU_PATH,
        payload=payload, headers=request_headers,
        params=params, timeout=timeout,
    )


def wait_for_received_order(session, base_url, order_id, max_wait=1):
    end_time = time.monotonic() + max_wait
    while time.monotonic() < end_time:
        response = send_request(session, "GET", base_url + "/simulator/last-request")
        assert response.status_code == 200
        body = response.json()
        if body.get("body", {}).get("orderId") == order_id:
            return
        time.sleep(0.05)

    raise AssertionError("The TIMEOUT request did not reach the isolated server in time.")
