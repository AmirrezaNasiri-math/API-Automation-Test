import groovy.json.JsonSlurper

// PERF-S0-001 to PERF-S0-006: a fast response must also be correct.
try {
    assert prev.getResponseCode() == '200': 'Expected HTTP 200'
    assert prev.getContentType().toLowerCase().contains('application/json'): 'Expected JSON'
    def body = new JsonSlurper().parseText(prev.getResponseDataAsString())
    assert body instanceof Map: 'Expected a JSON object'
    def request = vars.getObject('perf_request')
    def route = vars.get('route')
    def expected = [BA_S: ['S', '0', 'SUCCESS'],
                    BA_F: ['F', '5001', 'FULFILLMENT_FAILED'],
                    AB_S: ['S', '0', 'SUCCESS'],
                    AB_F: ['F', '5001', 'FULFILLMENT_FAILED'],
                    ZERO_S: ['S', '0', 'SUCCESS'],
                    GIFT_I: ['I', '5002', 'PARTIAL_FULFILLMENT']][route]

    assert body.fulfillmentStatus == expected[0]: 'Wrong fulfillment status'
    assert body.statusCode == expected[1]: 'Wrong business code'
    assert body.statusDesc == expected[2]: 'Wrong business description'
    ['orderId', 'ipsReferenceId', 'msisdn', 'service', 'version'].each { field ->
        assert body[field] == request[field]: "Wrong ${field}; possible mixed responses"
    }
    def modeHeader = prev.getResponseHeaders() =~ /(?im)^X-Stub-Mode-Effective:[ \t]*([^\r\n]+)/
    assert modeHeader.find(): 'Missing effective mode header'
    assert modeHeader.group(1).trim() == vars.get('stub_mode'): 'Wrong effective mode'
    def simulatorHeader = prev.getResponseHeaders() =~ /(?im)^X-Simulator:[ \t]*fu-v3[ \t]*\r?$/
    assert simulatorHeader.find(): 'Wrong simulator header'

    if (route in ['BA_S', 'BA_F']) {
        assert body.paymentDetails == request.paymentDetails: 'Bank payment changed'
        assert body.abPayableAmount == 0
        assert body.abCharged == false
        assert body.activationDetails == []
    } else if (route in ['AB_S', 'AB_F', 'ZERO_S']) {
        def amount = route == 'AB_S' ? request.abPayableAmount : 0
        assert body.abCharged == (route == 'AB_S'): 'Wrong charge flag'
        assert body.abPayableAmount == (route == 'ZERO_S' ? 0 : request.abPayableAmount)
        assert body.paymentDetails.paymentId == 'AB'
        assert body.paymentDetails.paidAmount instanceof Number
        assert body.paymentDetails.paidAmount == amount: 'Wrong parent paid amount'
        def members = body.paymentDetails.paymentMembers
        assert members instanceof List && members.size() == 1
        assert members[0].paymentId == 'AB'
        assert members[0].paidAmount instanceof Number
        assert members[0].paidAmount == amount: 'Wrong AB member amount'
    } else if (route == 'GIFT_I') {
        assert body.abCharged == false
        assert body.paymentDetails == request.paymentDetails
        def items = body.activationDetails
        assert items instanceof List && items.size() == 2: 'Expected two gift items'
        assert items[0].status == 'S' && items[0].statusCode == '0'
        assert items[1].status == 'F' && items[1].statusCode == '5004'
        items.each { item ->
            assert item.fulfillmentReferenceId: 'Missing gift reference'
            assert item.amount == 1630000: 'Wrong generated gift amount'
        }
    }
} catch (Exception | AssertionError error) {
    AssertionResult.setFailure(true)
    AssertionResult.setFailureMessage(error.toString())
}
