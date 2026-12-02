import json

import allure


def hide_sensitive_values(value):
    if isinstance(value, dict):
        safe_value = {}
        for key, item in value.items():
            if key.lower() in ("authorization", "msisdn", "servicemsisdn"):
                safe_value[key] = "***"
            else:
                safe_value[key] = hide_sensitive_values(item)
        return safe_value

    if isinstance(value, list):
        return [hide_sensitive_values(item) for item in value]

    return value


def attach_json(name, value):
    safe_value = hide_sensitive_values(value)
    allure.attach(
        json.dumps(safe_value, ensure_ascii=False, indent=2),
        name=name,
        attachment_type=allure.attachment_type.JSON,
    )


def attach_response(response):
    attach_json("Response headers", dict(response.headers))
    allure.attach(
        str(response.status_code),
        name="HTTP status",
        attachment_type=allure.attachment_type.TEXT,
    )
    try:
        attach_json("Response body", response.json())
    except ValueError:
        allure.attach(
            response.text,
            name="Non-JSON response body",
            attachment_type=allure.attachment_type.TEXT,
        )
