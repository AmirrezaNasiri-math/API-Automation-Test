import groovy.json.JsonSlurper

// Abort the plan before load if the expected simulator is not available.
try {
    assert prev.getResponseCode() == '200': 'Health check must return HTTP 200'
    def body = new JsonSlurper().parseText(prev.getResponseDataAsString())
    assert body.status == 'UP'
    assert body.service == 'fu-v3-simulator'
    assert body.version == '3.0'
    assert body.path == props.getProperty('fu.path', '/com/api/v3/final-update')
} catch (Exception | AssertionError error) {
    AssertionResult.setFailure(true)
    AssertionResult.setFailureMessage('Start the normal COM simulator first. ' + error.toString())
}
