import json
import uuid

from config import DATA_DIR


def make_payload(name):
    path = DATA_DIR / "samples" / (name + "-request.json")
    with path.open(encoding="utf-8") as file:
        payload = json.load(file)

    payload["orderId"] = "QA-" + uuid.uuid4().hex[:16]
    payload["ipsReferenceId"] = str(uuid.uuid4().int)[:18]
    return payload


def set_value(payload, field_path, value):
    parts = field_path.replace("[", ".").replace("]", "").split(".")
    current = payload
    for part in parts[:-1]:
        if isinstance(current, list):
            current = current[int(part)]
        else:
            current = current[part]

    if isinstance(current, list):
        current[int(parts[-1])] = value
    else:
        current[parts[-1]] = value


def remove_value(payload, field_path):
    parts = field_path.split(".")
    current = payload
    for part in parts[:-1]:
        current = current[part]
    del current[parts[-1]]


def get_value(payload, field_path):
    parts = field_path.replace("[", ".").replace("]", "").split(".")
    current = payload
    for part in parts:
        if isinstance(current, list):
            current = current[int(part)]
        else:
            current = current[part]
    return current


def set_bank_amount(payload, amount, tax=0):
    for field in payload["amountDetails"]:
        payload["amountDetails"][field] = 0
    payload["amountDetails"]["totalAmount"] = amount
    payload["amountDetails"]["taxAmount"] = tax
    payload["amountDetails"]["totalPaidAmount"] = amount + tax
    payload["amountDetails"]["bankPaidAmount"] = amount + tax
    payload["paymentDetails"]["paidAmount"] = amount + tax
    payload["abPayableAmount"] = 0


def zero_all_money(payload):
    for field in payload["amountDetails"]:
        payload["amountDetails"][field] = 0
    payload["abPayableAmount"] = 0
    payload["paymentDetails"]["paidAmount"] = 0
    for member in payload["paymentDetails"]["paymentMembers"]:
        member["paidAmount"] = 0


def add_gift_items(payload):
    payload["activationDetails"] = [
        {
            "serviceName": "GenericGiftBoltonMulti",
            "serviceMsisdn": "9351111111",
            "offerCode": "OFFER_A",
            "amount": 1000,
        },
        {
            "serviceName": "GenericGiftBoltonMulti",
            "serviceMsisdn": "9352222222",
            "offerCode": "OFFER_B",
            "amount": 2000,
        },
    ]
    set_bank_amount(payload, 3000)


def add_mixed_payment(payload):
    payload["abPayableAmount"] = 2000
    payload["amountDetails"]["totalAmount"] = 3000
    payload["amountDetails"]["taxAmount"] = 0
    payload["amountDetails"]["totalPaidAmount"] = 1000
    payload["amountDetails"]["bankPaidAmount"] = 1000
    payload["paymentDetails"] = {
        "paymentId": "PP",
        "paymentDesc": "Mixed Payment",
        "paidAmount": 1000,
        "paymentMembers": [
            {"paymentId": "BA", "paymentDesc": "Bank Payment", "paidAmount": 1000},
            {"paymentId": "AB", "paymentDesc": "Account Balance", "paidAmount": 0},
        ],
    }
