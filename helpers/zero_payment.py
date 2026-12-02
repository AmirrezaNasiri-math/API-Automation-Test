from helpers.assertions import assert_number


def assert_zero_payment_amounts(body):
    """ZERO_S must report no payment, even when the request contains amounts."""
    assert_number(body["abPayableAmount"], 0)
    assert body["abCharged"] is False

    payment = body["paymentDetails"]
    assert payment["paymentId"] == "AB"
    assert_number(payment["paidAmount"], 0)
    members = payment["paymentMembers"]
    assert isinstance(members, list) and members, "ZERO_S must return its payment members."
    for member in members:
        assert_number(member["paidAmount"], 0)

    # The current FU response does not include amountDetails.
    # If a later build returns it, every returned monetary value must also be zero.
    if "amountDetails" in body:
        amounts = body["amountDetails"]
        assert isinstance(amounts, dict), "amountDetails must be a JSON object."
        for value in amounts.values():
            assert_number(value, 0)
